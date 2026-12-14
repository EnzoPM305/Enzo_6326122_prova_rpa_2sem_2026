from collections import Counter
import csv
import logging
from email.message import EmailMessage
from pathlib import Path
import smtplib

import openpyxl

from config.settings import SAIDA_DIR, carregar_config


def montar_resumo(saida_dir: Path) -> str:
    resumo = []

    caminho_lote = saida_dir / "lote_resultado.csv"
    contagem_lote = Counter()

    if caminho_lote.exists():
        with open(caminho_lote, "r", encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            contagem_lote.update(
                linha["status"] for linha in leitor if linha.get("status")
            )

    resumo.append("=== RESULTADO DO LOTE ===")
    for status, quantidade in sorted(contagem_lote.items()):
        resumo.append(f"{status}: {quantidade}")

    caminho_excel = saida_dir / "relatorio_faturas.xlsx"

    resumo.append("\n=== RELATÓRIO DE FATURAS ===")

    abas = ["faturas", "pendencias", "anomalias"]
    contagens_abas = {aba: 0 for aba in abas}

    if caminho_excel.exists():
        wb = openpyxl.load_workbook(
            caminho_excel,
            read_only=True,
            data_only=True,
        )

        try:
            for aba in abas:
                if aba in wb.sheetnames:
                    contagens_abas[aba] = max(0, wb[aba].max_row - 1)
        finally:
            wb.close()

    for aba, quantidade in contagens_abas.items():
        resumo.append(f"{aba.capitalize()}: {quantidade}")

    caminho_erp = saida_dir / "lancamentos_erp.csv"

    contagem_erp = Counter()

    if caminho_erp.exists():
        with open(caminho_erp, "r", encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            contagem_erp.update(
                linha["status"] for linha in leitor if linha.get("status")
            )

    resumo.append("\n=== LANÇAMENTOS ERP ===")

    for status in ["LANCADO", "JA_LANCADO", "FALHA"]:
        resumo.append(f"{status}: {contagem_erp.get(status, 0)}")

    caminho_portal = saida_dir / "portal_aprovacoes.csv"

    contagem_portal = Counter()

    if caminho_portal.exists():
        with open(caminho_portal, "r", encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            contagem_portal.update(
                linha["status"] for linha in leitor if linha.get("status")
            )

    resumo.append("\n=== APROVAÇÕES DO PORTAL ===")

    for status in ["APROVADA", "AGUARDANDO_HUMANO"]:
        resumo.append(f"{status}: {contagem_portal.get(status, 0)}")

    caminho_catalogo = saida_dir / "catalogo.csv"
    total_produtos = 0

    if caminho_catalogo.exists():
        with open(
            caminho_catalogo,
            "r",
            encoding="utf-8",
            newline="",
        ) as arquivo:
            leitor = csv.DictReader(arquivo)
            total_produtos = len(list(leitor))

    resumo.append("\n=== CATÁLOGO ===")
    resumo.append(f"Total de produtos: {total_produtos}")

    return "\n".join(resumo)


def executar_email() -> None:
    config = carregar_config()

    msg = EmailMessage()
    msg["From"] = config["EMAIL_REMETENTE"]
    msg["To"] = config["EMAIL_DESTINATARIO"]
    msg["Subject"] = f"[RPA ContaFacil] Resumo da execucao - {config['BOT_NAME']}"

    msg.set_content(montar_resumo(SAIDA_DIR))

    caminho = SAIDA_DIR / "relatorio_faturas.xlsx"

    if caminho.exists():
        msg.add_attachment(
            caminho.read_bytes(),
            maintype="application",
            subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename="relatorio_faturas.xlsx",
        )

    with smtplib.SMTP(
        config["SMTP_HOST"],
        config["SMTP_PORT"],
        timeout=config["TIMEOUT_SEGUNDOS"],
    ) as smtp:

        if config["SMTP_USE_TLS"]:
            smtp.starttls()

        if config["SMTP_SENHA"]:
            smtp.login(
                config.get("SMTP_USUARIO", config["EMAIL_REMETENTE"]),
                config["SMTP_SENHA"],
            )
        smtp.send_message(msg)

    logging.info("E-mail de resumo enviado com sucesso.")
