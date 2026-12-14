import csv
import json
import logging
import queue
import threading
from pathlib import Path
from typing import Any

import openpyxl
import requests
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from config.settings import ESTADO_DIR, SAIDA_DIR, carregar_config
from modules.faturas import executar_faturas


class ErroTemporarioERP(Exception):
    pass


def carregar_estado(caminho: Path) -> dict[str, Any]:
    if caminho.exists():
        with open(caminho, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    else:
        return {}


def salvar_estado(caminho: Path, estado: dict[str, Any]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(json.dumps(estado, ensure_ascii=False, indent=2))


def carregar_faturas_relatorio(
    caminho_excel: Path,
) -> list[dict[str, Any]]:
    wb = openpyxl.load_workbook(caminho_excel, data_only=True)
    ws = wb["faturas"]

    header = [cell.value for cell in next(ws.iter_rows())]
    indices = {col: i for i, col in enumerate(header)}

    registros = []

    for row in ws.iter_rows(min_row=2):
        registro = {col: row[indices[col]].value for col in header}
        registros.append(registro)

    wb.close()
    return registros


def enviar_lancamento_erp(
    fatura: dict[str, Any], config: dict[str, Any]
) -> tuple[str, str, int]:
    tentativas = 0

    @retry(
        retry=retry_if_exception_type(
            (
                ErroTemporarioERP,
                requests.ConnectionError,
                requests.Timeout,
            )
        ),
        stop=stop_after_attempt(config["MAX_RETRIES"]),
        wait=wait_exponential(multiplier=0.5, min=0.5, max=4),
        reraise=True,
    )
    def _enviar():
        nonlocal tentativas
        tentativas += 1

        url = config["API_ERP_URL"]

        payload = {
            "numero": fatura["numero"],
            "documento": fatura["documento"],
            "vencimento": fatura["vencimento"],
            "valor_brl": fatura["valor_brl"],
        }

        headers = {"Authorization": f"Bearer {config['API_ERP_TOKEN']}"}

        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=config["TIMEOUT_SEGUNDOS"],
        )

        if response.status_code == 201:
            return (
                "LANCADO",
                str(response.json().get("id_erp", "")),
                tentativas,
            )

        if response.status_code == 409:
            return "JA_LANCADO", "", tentativas

        if response.status_code == 503:
            raise ErroTemporarioERP("ERP temporariamente indisponível")

        logging.error(
            "Falha ao enviar fatura %s. HTTP %s",
            fatura["numero"],
            response.status_code,
        )

        return "FALHA", "", tentativas

    try:
        return _enviar()

    except (
        ErroTemporarioERP,
        requests.ConnectionError,
        requests.Timeout,
    ):
        logging.error(
            "Falha após tentativas de envio da fatura %s",
            fatura["numero"],
        )

        return "FALHA", "", tentativas


def executar_erp() -> None:
    config = carregar_config()

    caminho_excel = SAIDA_DIR / "relatorio_faturas.xlsx"

    if not caminho_excel.exists():
        executar_faturas()

    faturas = carregar_faturas_relatorio(caminho_excel)

    caminho_estado = ESTADO_DIR / "estado.json"

    estado = carregar_estado(caminho_estado)
    estado_erp = estado.setdefault("erp", {})

    fila: queue.Queue[dict[str, Any] | None] = queue.Queue()
    resultados: list[dict[str, Any]] = []
    lock = threading.Lock()

    for fatura in faturas:
        numero = fatura["numero"]

        if numero in estado_erp and estado_erp[numero].get("status") in {
            "LANCADO",
            "JA_LANCADO",
        }:
            resultados.append(
                {
                    "numero": numero,
                    "status": "JA_LANCADO",
                    "id_erp": estado_erp[numero].get("id_erp", ""),
                    "tentativas": 0,
                }
            )

        else:
            fila.put(fatura)

    def worker() -> None:
        while True:
            item = fila.get()

            try:
                if item is None:
                    break

                numero = item["numero"]

                status, id_erp, tentativas = enviar_lancamento_erp(item, config)

                resultado = {
                    "numero": numero,
                    "status": status,
                    "id_erp": id_erp,
                    "tentativas": tentativas,
                }

                with lock:
                    resultados.append(resultado)

                    if status in {"LANCADO", "JA_LANCADO"}:
                        estado_erp[numero] = {
                            "status": status,
                            "id_erp": id_erp,
                        }

                        salvar_estado(caminho_estado, estado)

            finally:
                fila.task_done()

    threads = [threading.Thread(target=worker, daemon=True) for _ in range(2)]

    for thread in threads:
        thread.start()

    fila.put(None)
    fila.put(None)

    fila.join()

    for thread in threads:
        thread.join()

    resultados.sort(key=lambda resultado: resultado["numero"])

    caminho_csv = SAIDA_DIR / "lancamentos_erp.csv"

    SAIDA_DIR.mkdir(parents=True, exist_ok=True)

    with open(
        caminho_csv,
        "w",
        encoding="utf-8",
        newline="",
    ) as arquivo:

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=[
                "numero",
                "status",
                "id_erp",
                "tentativas",
            ],
        )

        escritor.writeheader()
        escritor.writerows(resultados)
