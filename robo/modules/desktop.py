
import csv
import logging
import time

from decimal import Decimal, InvalidOperation

import pyautogui
import pygetwindow as gw

from config.settings import SAIDA_DIR


pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.2

TITULO_ERP = "ERP Legado - Contas a Pagar"


def carregar_aprovados() -> list[dict]:
    caminho = SAIDA_DIR / "lote_resultado.csv"

    if not caminho.exists():
        logging.error("Arquivo lote_resultado.csv não encontrado.")
        return []

    registros = []

    with open(
        caminho,
        mode="r",
        encoding="utf-8",
        newline=""
    ) as arquivo:

        leitor = csv.DictReader(arquivo)

        for linha in leitor:
            if linha.get("status") == "APROVADO":
                registros.append(linha)

    return registros


def formatar_valor(valor: str) -> str:
    try:
        numero = Decimal(valor.strip().replace(",", "."))

        if not numero.is_finite():
            raise ValueError("Valor não finito.")

        return format(numero, ".2f").replace(".", ",")

    except (InvalidOperation, ValueError):
        raise ValueError(f"Valor inválido: {valor}")


def localizar_janela():
    janelas = gw.getWindowsWithTitle(TITULO_ERP)

    if not janelas:
        logging.error("Janela do ERP não encontrada.")
        return None

    janela = janelas[0]

    if janela.isMinimized:
        janela.restore()

    janela.activate()
    time.sleep(0.5)

    return janela


def focar_primeiro_campo(janela) -> None:
    pyautogui.click(
        janela.left + 250,
        janela.top + 90
    )

    time.sleep(0.2)


def capturar_evidencia(nome: str) -> None:
    pasta = SAIDA_DIR / "evidencias"

    pasta.mkdir(
        parents=True,
        exist_ok=True
    )

    caminho = pasta / nome

    pyautogui.screenshot().save(caminho)

    logging.info("Evidência salva: %s", caminho)


def lancar_pagamento(registro: dict, janela) -> bool:
    campos = [
        registro["id_pagamento"].strip(),
        registro["cnpj"].strip(),
        formatar_valor(registro["valor"]),
        registro["vencimento"].strip()
    ]

    focar_primeiro_campo(janela)

    for campo in campos:
        pyautogui.hotkey("ctrl", "a")
        pyautogui.press("backspace")
        pyautogui.write(campo, interval=0.02)
        pyautogui.press("tab")

    pyautogui.press("enter")

    time.sleep(0.5)

    erros = gw.getWindowsWithTitle("ERP Legado - Erro")

    if erros:
        logging.error(
            "Falha ao lançar o pagamento %s.",
            registro["id_pagamento"]
        )

        pyautogui.press("enter")
        time.sleep(0.3)

        return False

    logging.info(
        "Pagamento lançado: %s",
        registro["id_pagamento"]
    )

    return True


def executar_desktop() -> None:
    registros = carregar_aprovados()

    logging.info(
        "Total de pagamentos aprovados encontrados: %s",
        len(registros)
    )

    if not registros:
        logging.warning("Nenhum pagamento aprovado encontrado.")
        return

    janela = localizar_janela()

    if janela is None:
        return

    capturar_evidencia("erp_inicial.png")

    total_lancados = 0
    total_falhas = 0

    for registro in registros:
        try:
            sucesso = lancar_pagamento(registro, janela)

            if sucesso:
                total_lancados += 1
            else:
                total_falhas += 1
                logging.warning(
                    "Pagamento %s não foi lançado. Próximo item será processado.",
                    registro["id_pagamento"]
                )

        except Exception:
            total_falhas += 1

            logging.exception(
                "Erro inesperado no pagamento %s.",
                registro.get("id_pagamento", "")
            )

    capturar_evidencia("erp_final.png")

    logging.info(
        "Processamento concluído. Lançados: %s | Falhas: %s | Total: %s",
        total_lancados,
        total_falhas,
        len(registros)
    )
