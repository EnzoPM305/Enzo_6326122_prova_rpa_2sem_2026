import csv
import json
import logging
from pathlib import Path
from typing import Any
from urllib.parse import quote, urljoin

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from config.settings import SAIDA_DIR, ESTADO_DIR, carregar_config


def salvar_estado(caminho: Path, estado: dict[str, Any]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)

    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(estado, arquivo, ensure_ascii=False, indent=2)


def carregar_estado(caminho: Path) -> dict[str, Any]:
    if caminho.exists():
        with open(caminho, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)

    return {}


def executar_portal() -> None:
    config = carregar_config()

    SAIDA_DIR.mkdir(parents=True, exist_ok=True)

    caminho_estado = ESTADO_DIR / "estado.json"
    estado = carregar_estado(caminho_estado)
    estado_portal = estado.setdefault("portal", {})

    caminho_pendencias = SAIDA_DIR / "portal_pendencias.csv"
    caminho_aprovacoes = SAIDA_DIR / "portal_aprovacoes.csv"

    opcoes = Options()
    opcoes.add_argument("--headless=new")
    opcoes.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=opcoes)
    wait = WebDriverWait(driver, config["TIMEOUT_SEGUNDOS"])

    resultados_pendencias = []
    resultados_aprovacoes = []

    mapa_centro_custo = {
        "Tecnologia": "CC-100",
        "Limpeza": "CC-200",
        "Logistica": "CC-300",
        "Escritorio": "CC-400",
        "Marketing": "CC-500",
    }

    try:
        driver.get(config["PORTAL_URL"])

        wait.until(EC.visibility_of_element_located((By.ID, "usuario"))).send_keys(
            config["PORTAL_USUARIO"]
        )

        driver.find_element(By.ID, "senha").send_keys(config["PORTAL_SENHA"])

        driver.find_element(By.ID, "entrar").click()

        wait.until(EC.url_contains("faturas.html"))

        while True:
            wait.until(EC.visibility_of_element_located((By.ID, "conteudo")))

            linhas = driver.find_elements(
                By.XPATH,
                "//table[@id='tabela-faturas']/tbody/tr",
            )

            for linha in linhas:
                numero = linha.find_element(By.CSS_SELECTOR, ".numero").text.strip()

                fornecedor = linha.find_element(
                    By.CSS_SELECTOR, ".fornecedor"
                ).text.strip()

                cnpj = linha.find_element(By.CSS_SELECTOR, ".cnpj").text.strip()

                categoria = linha.find_element(
                    By.CSS_SELECTOR, ".categoria"
                ).text.strip()

                valor_bruto = linha.find_element(By.CSS_SELECTOR, ".valor").text.strip()

                valor = float(valor_bruto.replace(".", "").replace(",", "."))

                vencimento = linha.find_element(
                    By.CSS_SELECTOR, ".vencimento"
                ).text.strip()

                fatura = {
                    "numero": numero,
                    "fornecedor": fornecedor,
                    "cnpj": cnpj,
                    "categoria": categoria,
                    "valor": valor,
                    "vencimento": vencimento,
                }

                resultados_pendencias.append(fatura)

            botao_proxima = driver.find_elements(By.ID, "proxima")

            if not botao_proxima or not botao_proxima[0].is_enabled():
                break

            info_pagina = driver.find_element(By.ID, "info-pagina").text.strip()

            botao_proxima[0].click()

            wait.until(
                lambda d: d.find_element(By.ID, "info-pagina").text.strip()
                != info_pagina
            )

        with open(
            caminho_pendencias,
            "w",
            encoding="utf-8",
            newline="",
        ) as arquivo:
            campos = [
                "numero",
                "fornecedor",
                "cnpj",
                "categoria",
                "valor",
                "vencimento",
            ]

            escritor = csv.DictWriter(
                arquivo,
                fieldnames=campos,
            )

            escritor.writeheader()

            for fatura in resultados_pendencias:
                registro = fatura.copy()
                registro["valor"] = f"{fatura['valor']:.2f}"
                escritor.writerow(registro)

        aba_original = driver.current_window_handle

        for fatura in resultados_pendencias:
            numero = fatura["numero"]
            valor = fatura["valor"]
            categoria = fatura["categoria"]

            registro_estado = estado_portal.get(numero, {})

            if registro_estado.get("status") == "APROVADA":
                resultados_aprovacoes.append(
                    {
                        "numero": numero,
                        "centro_custo": registro_estado.get("centro_custo", ""),
                        "status": "APROVADA",
                        "protocolo": registro_estado.get("protocolo", ""),
                    }
                )
                continue

            if valor > config["LIMITE_ALCADA"]:
                resultado = {
                    "numero": numero,
                    "centro_custo": "",
                    "status": "AGUARDANDO_HUMANO",
                    "protocolo": "",
                }

                estado_portal[numero] = {
                    "centro_custo": "",
                    "status": "AGUARDANDO_HUMANO",
                    "protocolo": "",
                }

                resultados_aprovacoes.append(resultado)
                salvar_estado(caminho_estado, estado)
                continue

            codigo_cc = mapa_centro_custo.get(categoria)

            if codigo_cc is None:
                logging.error(
                    "Centro de custo não encontrado para a categoria %s",
                    categoria,
                )

                resultado = {
                    "numero": numero,
                    "centro_custo": "",
                    "status": "AGUARDANDO_HUMANO",
                    "protocolo": "",
                }

                estado_portal[numero] = resultado.copy()
                resultados_aprovacoes.append(resultado)
                salvar_estado(caminho_estado, estado)
                continue

            try:
                url_aprovacao = urljoin(
                    driver.current_url,
                    f"aprovar.html?numero={quote(numero)}",
                )

                driver.get(url_aprovacao)

                elemento_cc = wait.until(
                    EC.element_to_be_clickable((By.ID, "centro-custo"))
                )

                Select(elemento_cc).select_by_value(codigo_cc)

                wait.until(
                    EC.frame_to_be_available_and_switch_to_it(
                        (By.ID, "frame-observacao")
                    )
                )

                campo_observacao = wait.until(
                    EC.visibility_of_element_located((By.ID, "observacao"))
                )

                campo_observacao.send_keys(
                    f"Aprovado pelo robo - RA {config['RA_ALUNO']}"
                )

                driver.switch_to.default_content()

                wait.until(EC.element_to_be_clickable((By.ID, "aprovar"))).click()

                alerta = wait.until(EC.alert_is_present())
                alerta.accept()

                wait.until(
                    EC.element_to_be_clickable((By.ID, "link-comprovante"))
                ).click()

                wait.until(lambda d: len(d.window_handles) > 1)

                driver.switch_to.window(driver.window_handles[-1])

                protocolo = wait.until(
                    EC.visibility_of_element_located((By.ID, "protocolo"))
                ).text.strip()

                driver.close()

                driver.switch_to.window(aba_original)

                resultado = {
                    "numero": numero,
                    "centro_custo": codigo_cc,
                    "status": "APROVADA",
                    "protocolo": protocolo,
                }

                estado_portal[numero] = {
                    "centro_custo": codigo_cc,
                    "status": "APROVADA",
                    "protocolo": protocolo,
                }

                resultados_aprovacoes.append(resultado)

                salvar_estado(caminho_estado, estado)

            except Exception:
                logging.exception(
                    "Erro ao processar aprovação da fatura %s",
                    numero,
                )

                if len(driver.window_handles) > 1:
                    for aba in driver.window_handles:
                        if aba != aba_original:
                            driver.switch_to.window(aba)
                            driver.close()

                driver.switch_to.window(aba_original)

                resultados_aprovacoes.append(
                    {
                        "numero": numero,
                        "centro_custo": "",
                        "status": "FALHA",
                        "protocolo": "",
                    }
                )

    finally:
        driver.quit()

    with open(
        caminho_aprovacoes,
        "w",
        encoding="utf-8",
        newline="",
    ) as arquivo:
        campos = [
            "numero",
            "centro_custo",
            "status",
            "protocolo",
        ]

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=campos,
        )

        escritor.writeheader()
        escritor.writerows(resultados_aprovacoes)
