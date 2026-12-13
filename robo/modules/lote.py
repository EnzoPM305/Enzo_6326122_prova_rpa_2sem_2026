
import csv
import logging
import math

from datetime import datetime

import pandas as pd

from config.settings import (
    carregar_config,
    DADOS_DIR,
    SAIDA_DIR
)


def normalizar_valor(texto: str) -> float | None:
    valor = texto.strip().replace("R$", "").strip()

    if not valor:
        return None

    if "," in valor:
        valor = valor.replace(".", "")
        valor = valor.replace(",", ".")

    try:
        numero = float(valor)

        if not math.isfinite(numero):
            return None

        return numero

    except ValueError:
        return None


def validar_cnpj(texto_original: str) -> tuple[bool, str]:
    digitos = "".join(
        caractere
        for caractere in texto_original
        if caractere.isdigit()
    )

    if len(digitos) != 14 or len(set(digitos)) == 1:
        return False, texto_original.strip()

    pesos_primeiro = [
        5, 4, 3, 2, 9, 8,
        7, 6, 5, 4, 3, 2
    ]

    soma = sum(
        int(digitos[i]) * pesos_primeiro[i]
        for i in range(12)
    )

    resto = soma % 11
    primeiro_digito = 0 if resto < 2 else 11 - resto

    if primeiro_digito != int(digitos[12]):
        return False, texto_original.strip()

    pesos_segundo = [
        6, 5, 4, 3, 2, 9, 8,
        7, 6, 5, 4, 3, 2
    ]

    soma = sum(
        int(digitos[i]) * pesos_segundo[i]
        for i in range(13)
    )

    resto = soma % 11
    segundo_digito = 0 if resto < 2 else 11 - resto

    if segundo_digito != int(digitos[13]):
        return False, texto_original.strip()

    cnpj_formatado = (
        f"{digitos[:2]}."
        f"{digitos[2:5]}."
        f"{digitos[5:8]}/"
        f"{digitos[8:12]}-"
        f"{digitos[12:]}"
    )

    return True, cnpj_formatado


def normalizar_vencimento(texto: str) -> str:
    texto = texto.strip()

    formatos = [
        "%d/%m/%Y",
        "%Y-%m-%d"
    ]

    for formato in formatos:
        try:
            data = datetime.strptime(texto, formato)
            return data.strftime("%d/%m/%Y")

        except ValueError:
            continue

    raise ValueError(
        f"Formato de vencimento inválido: {texto}"
    )


def carregar_fornecedores() -> dict[str, str]:
    caminho = DADOS_DIR / "fornecedores.xlsx"

    df = pd.read_excel(
        caminho,
        dtype={"documento": str}
    )

    fornecedores = {}

    for _, linha in df.iterrows():
        valido, cnpj = validar_cnpj(
            str(linha["documento"])
        )

        if valido:
            fornecedores[cnpj] = str(
                linha["categoria"]
            ).strip()

    return fornecedores


def decidir_lote(
    registros: list[dict],
    fornecedores: dict[str, str],
    limite_alcada: float,
    limite_marketing: float
) -> list[dict]:

    resultado = []

    for registro in registros:
        id_pagamento = (
            registro.get("id_pagamento") or ""
        ).strip()

        texto_cnpj = (
            registro.get("cnpj_fornecedor")
            or registro.get("cnpj")
            or ""
        ).strip()

        texto_valor = (
            registro.get("valor") or ""
        ).strip()

        texto_vencimento = (
            registro.get("vencimento") or ""
        ).strip()

        valor = normalizar_valor(texto_valor)

        if valor is None or valor <= 0:
            resultado.append({
                "id_pagamento": id_pagamento,
                "cnpj": "",
                "valor": "",
                "vencimento": "",
                "status": "ERRO_CRITICO"
            })

            logging.error(
                "Pagamento %s com valor inválido.",
                id_pagamento
            )

            break

        vencimento = normalizar_vencimento(
            texto_vencimento
        )

        valido, cnpj = validar_cnpj(texto_cnpj)

        if not valido:
            resultado.append({
                "id_pagamento": id_pagamento,
                "cnpj": texto_cnpj,
                "valor": f"{valor:.2f}",
                "vencimento": vencimento,
                "status": "REJEITADO_CADASTRO"
            })

            logging.warning(
                "Pagamento %s rejeitado: CNPJ inválido.",
                id_pagamento
            )

            continue

        if valor > limite_alcada:
            resultado.append({
                "id_pagamento": id_pagamento,
                "cnpj": cnpj,
                "valor": f"{valor:.2f}",
                "vencimento": vencimento,
                "status": "AUDITORIA"
            })

            logging.warning(
                "Pagamento %s encaminhado para auditoria: "
                "limite de alçada excedido.",
                id_pagamento
            )

            continue

        categoria = fornecedores.get(cnpj)

        if (
            categoria == "Marketing"
            and valor > limite_marketing
        ):
            resultado.append({
                "id_pagamento": id_pagamento,
                "cnpj": cnpj,
                "valor": f"{valor:.2f}",
                "vencimento": vencimento,
                "status": "AUDITORIA"
            })

            logging.warning(
                "Pagamento %s encaminhado para auditoria: "
                "limite de Marketing excedido.",
                id_pagamento
            )

            continue

        resultado.append({
            "id_pagamento": id_pagamento,
            "cnpj": cnpj,
            "valor": f"{valor:.2f}",
            "vencimento": vencimento,
            "status": "APROVADO"
        })

        logging.info(
            "Pagamento %s aprovado.",
            id_pagamento
        )

    else:
        return resultado

    for registro in registros[len(resultado):]:
        resultado.append({
            "id_pagamento": (
                registro.get("id_pagamento") or ""
            ).strip(),
            "cnpj": "",
            "valor": "",
            "vencimento": "",
            "status": "NAO_PROCESSADO"
        })

    return resultado


def executar_lote() -> None:
    cfg = carregar_config()

    limite_alcada = float(cfg["LIMITE_ALCADA"])
    limite_marketing = float(cfg["LIMITE_MARKETING"])

    fornecedores = carregar_fornecedores()

    arquivos = [
        DADOS_DIR / "lotes" / "lote_01.csv",
        DADOS_DIR / "lotes" / "lote_02.csv",
        DADOS_DIR / "lotes" / "lote_03.csv"
    ]

    resultado_final = []

    for caminho in arquivos:
        try:
            with open(
                caminho,
                mode="r",
                encoding="utf-8",
                newline=""
            ) as arquivo:

                leitor = csv.DictReader(
                    arquivo,
                    delimiter=";"
                )

                registros = []

                for linha in leitor:
                    registro_limpo = {
                        chave: (valor or "").strip()
                        for chave, valor in linha.items()
                        if chave is not None
                    }

                    registros.append(registro_limpo)

                resultado = decidir_lote(
                    registros,
                    fornecedores,
                    limite_alcada,
                    limite_marketing
                )

                for linha in resultado:
                    linha_com_lote = {
                        "lote": caminho.stem,
                        **linha
                    }

                    resultado_final.append(linha_com_lote)

        except (FileNotFoundError, OSError) as exc:
            logging.error(
                "Erro ao acessar o arquivo %s: %s",
                caminho.name,
                exc
            )

        finally:
            logging.info(
                "Finalizada tentativa de leitura do arquivo: %s",
                caminho.name
            )

    SAIDA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    caminho_saida = SAIDA_DIR / "lote_resultado.csv"

    colunas = [
        "lote",
        "id_pagamento",
        "cnpj",
        "valor",
        "vencimento",
        "status"
    ]

    with open(
        caminho_saida,
        mode="w",
        encoding="utf-8",
        newline=""
    ) as arquivo_saida:

        escritor = csv.DictWriter(
            arquivo_saida,
            fieldnames=colunas,
            delimiter=","
        )

        escritor.writeheader()
        escritor.writerows(resultado_final)

    logging.info(
        "Resultado dos lotes salvo em: %s",
        caminho_saida
    )
