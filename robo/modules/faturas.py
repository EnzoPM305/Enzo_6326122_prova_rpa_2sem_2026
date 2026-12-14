import asyncio
import logging
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import pdfplumber
import openpyxl
import aiohttp
from config.settings import carregar_config, DADOS_DIR, SAIDA_DIR


def normalizar_documento(doc_bruto: str) -> str:
    digitos = re.sub(r"\D", "", doc_bruto)
    if len(digitos) == 14:
        return f"{digitos[:2]}.{digitos[2:5]}.{digitos[5:8]}/{digitos[8:12]}-{digitos[12:]}"
    return digitos


def normalizar_data_br(data_bruta: str) -> str:
    if "-" in data_bruta:
        return datetime.strptime(data_bruta, "%Y-%m-%d").strftime("%d/%m/%Y")
    return data_bruta


def normalizar_valor_fatura(valor_bruto: str) -> float:
    limpo = valor_bruto.strip()
    if "," in limpo and "." in limpo:
        if limpo.rfind(",") > limpo.rfind("."):
            limpo = limpo.replace(".", "").replace(",", ".")
        else:
            limpo = limpo.replace(",", "")
    elif "," in limpo:
        limpo = limpo.replace(",", ".")
    return float(limpo)


def extrair_dados_fatura(caminho_pdf: Path) -> tuple[dict | None, str | None]:
    try:
        with pdfplumber.open(caminho_pdf) as pdf:
            texto = "\n".join(p.extract_text() or "" for p in pdf.pages)
    except Exception:
        return None, "ARQUIVO_ILEGIVEL"

    if not texto.strip():
        return None, "ARQUIVO_ILEGIVEL"

    padroes = {
        "numero": r"\b(NF-\d{4}-\d{4})\b",
        "documento": r"(?:CNPJ|Supplier ID|Tax ID)[:\s]+([\d./-]+)",
        "emissao": r"(?:Emissao|Issue date|Date)[:\s]+(\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2})",
        "vencimento": r"(?:Vencimento|Due date|Due)[:\s]+(\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2})",
        "valor_original": r"(?:VALOR TOTAL|Total)[:\s]+(?:R\$|USD|EUR)?\s*([\d.,]+)",
        "email_contato": r"([\w.+-]+@[\w-]+\.[\w.-]+)",
    }
    extraidos = {}
    for campo, padrao in padroes.items():
        match = re.search(padrao, texto)
        if match is None:
            return None, f"CAMPO_AUSENTE:{campo}"
        extraidos[campo] = match.group(1).strip()
    extraidos["documento"] = normalizar_documento(extraidos["documento"])
    extraidos["emissao"] = normalizar_data_br(extraidos["emissao"])
    extraidos["valor_original"] = normalizar_valor_fatura(extraidos["valor_original"])
    extraidos["vencimento"] = normalizar_data_br(extraidos["vencimento"])
    return extraidos, None


def carregar_fornecedores(caminho_xlsx: Path) -> dict[str, dict[str, str]]:
    wb = openpyxl.load_workbook(caminho_xlsx, data_only=True)
    ws = wb["fornecedores"]
    fornecedores = {}
    for linha in ws.iter_rows(min_row=2, values_only=True):
        documento, razao_social, categoria, _, moeda = linha
        if not documento:
            continue
        fornecedores[str(documento).strip()] = {
            "razao_social": razao_social,
            "categoria": categoria,
            "moeda": moeda,
        }
    wb.close()
    return fornecedores


async def buscar_cotacao_moeda(
    session: aiohttp.ClientSession, url_base: str, moeda: str
) -> float:
    async with session.get(f"{url_base}/{moeda}-BRL") as resp:
        resp.raise_for_status()
        dados = await resp.json()
        return float(dados[f"{moeda}BRL"]["bid"])


async def buscar_cotacoes(url_base: str, timeout_segundos: float) -> dict[str, float]:
    timeout = aiohttp.ClientTimeout(total=timeout_segundos)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        usd, eur = await asyncio.gather(
            buscar_cotacao_moeda(session, url_base, "USD"),
            buscar_cotacao_moeda(session, url_base, "EUR"),
        )
        return {"BRL": 1.0, "USD": usd, "EUR": eur}


def executar_faturas() -> None:
    config = carregar_config()
    fornecedores = carregar_fornecedores(DADOS_DIR / "fornecedores.xlsx")
    cotacoes = asyncio.run(
        buscar_cotacoes(config["API_COTACAO_URL"], config["TIMEOUT_SEGUNDOS"])
    )
    faturas = []
    pendencias = []
    for caminho_pdf in sorted((DADOS_DIR / "faturas").glob("*.pdf")):
        dados, motivo = extrair_dados_fatura(caminho_pdf)
        if motivo is not None:
            pendencias.append({"arquivo": caminho_pdf.name, "motivo": motivo})
            continue
        fornecedor = fornecedores.get(dados["documento"])
        if fornecedor is None:
            pendencias.append(
                {"arquivo": caminho_pdf.name, "motivo": "FORNECEDOR_NAO_CADASTRADO"}
            )
            continue
        moeda = fornecedor["moeda"]
        cotacao = cotacoes[moeda]
        valor_brl = round(dados["valor_original"] * cotacao, 2)
        faturas.append(
            {
                "arquivo": caminho_pdf.name,
                "numero": dados["numero"],
                "documento": dados["documento"],
                "emissao": dados["emissao"],
                "vencimento": dados["vencimento"],
                "valor_original": dados["valor_original"],
                "email_contato": dados["email_contato"],
                "razao_social": fornecedor["razao_social"],
                "categoria": fornecedor["categoria"],
                "moeda": moeda,
                "cotacao": cotacao,
                "valor_brl": valor_brl,
            }
        )
    contagem_numeros = Counter(f["numero"] for f in faturas)
    anomalias = []
    for f in faturas:
        if contagem_numeros[f["numero"]] > 1:
            anomalias.append(
                {
                    "arquivo": f["arquivo"],
                    "tipo": "NUMERO_DUPLICADO",
                    "detalhe": f"Numero {f['numero']} duplicado",
                }
            )
        if datetime.strptime(f["vencimento"], "%d/%m/%Y") < datetime.strptime(
            f["emissao"], "%d/%m/%Y"
        ):
            anomalias.append(
                {
                    "arquivo": f["arquivo"],
                    "tipo": "VENCIMENTO_ANTES_EMISSAO",
                    "detalhe": f"Vencimento {f['vencimento']} anterior a emissao {f['emissao']}",
                }
            )
        if f["valor_brl"] > config["LIMITE_ALCADA"]:
            anomalias.append(
                {
                    "arquivo": f["arquivo"],
                    "tipo": "VALOR_ACIMA_ALCADA",
                    "detalhe": f"Valor R$ {f['valor_brl']:.2f} acima da alcada",
                }
            )
    resumo_faturas = defaultdict(lambda: {"qtd_faturas": 0, "total_brl": 0.0})
    for f in faturas:
        resumo_faturas[f["razao_social"]]["qtd_faturas"] += 1
        resumo_faturas[f["razao_social"]]["total_brl"] += f["valor_brl"]
    faturas.sort(key=lambda x: x["numero"])
    pendencias.sort(key=lambda x: x["arquivo"])
    resumo_faturas_lista = [
        (razao, info["qtd_faturas"], round(info["total_brl"], 2))
        for razao, info in resumo_faturas.items()
    ]
    resumo_faturas_lista.sort(key=lambda x: x[2], reverse=True)
    anomalias.sort(key=lambda x: (x["arquivo"], x["tipo"]))
    wb = openpyxl.Workbook()
    ws_faturas = wb.active
    ws_faturas.title = "faturas"
    ws_faturas.append(
        [
            "arquivo",
            "numero",
            "documento",
            "razao_social",
            "categoria",
            "emissao",
            "vencimento",
            "moeda",
            "valor_original",
            "cotacao",
            "valor_brl",
            "email_contato",
        ]
    )
    ws_pendencias = wb.create_sheet("pendencias")
    ws_resumo = wb.create_sheet("resumo_fornecedor")
    ws_anomalias = wb.create_sheet("anomalias")
    ws_pendencias.append(["arquivo", "motivo"])
    ws_resumo.append(["razao_social", "qtd_faturas", "total_brl"])
    ws_anomalias.append(["arquivo", "tipo", "detalhe"])
    for f in faturas:
        ws_faturas.append(
            [
                f["arquivo"],
                f["numero"],
                f["documento"],
                f["razao_social"],
                f["categoria"],
                f["emissao"],
                f["vencimento"],
                f["moeda"],
                f["valor_original"],
                f["cotacao"],
                f["valor_brl"],
                f["email_contato"],
            ]
        )
    for p in pendencias:
        ws_pendencias.append([p["arquivo"], p["motivo"]])
    for r in resumo_faturas_lista:
        ws_resumo.append([r[0], r[1], r[2]])
    for a in anomalias:
        ws_anomalias.append([a["arquivo"], a["tipo"], a["detalhe"]])
    SAIDA_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(SAIDA_DIR / "relatorio_faturas.xlsx")
    wb.close()
    logging.info(
        "Relatório de faturas gerado: %d válidas, %d pendências, %d anomalias.",
        len(faturas),
        len(pendencias),
        len(anomalias),
    )
