import csv
import logging
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser
from config.settings import carregar_config, SAIDA_DIR
from modules.lote import normalizar_valor


def configurar_robots(
    url_catalogo: str, user_agent: str
) -> tuple[RobotFileParser, float]:
    robots_url = urljoin(url_catalogo, "/robots.txt")
    rp = RobotFileParser()
    rp.set_url(robots_url)
    rp.read()

    if not rp.can_fetch(user_agent, url_catalogo):
        logging.warning(
            f"User-Agent '{user_agent}' não tem permissão para acessar {url_catalogo}."
        )

    crawl_delay = rp.crawl_delay(user_agent)
    if crawl_delay is None:
        crawl_delay = 1.0

    return rp, crawl_delay


def extrair_produtos_pagina(html: str) -> list[dict[str, str]]:
    soup = BeautifulSoup(html, "html.parser")
    produtos = []

    for item in soup.select("article.produto-card"):
        promo = item.select_one("span.preco--promocional")
        if promo is not None:
            preco = promo.get_text(strip=True)
            em_promocao = "sim"
        else:
            preco = item.select_one("span.preco--regular").get_text(strip=True)
            em_promocao = "nao"
        sku = item.select_one("span.sku").get_text(strip=True)
        nome = " ".join(item.select_one("h3.produto-nome").get_text().split())
        fornecedor = item.select_one("span.fornecedor").get_text(strip=True)
        preco = f"{normalizar_valor(preco):.2f}"
        produtos.append(
            {
                "sku": sku,
                "nome": nome,
                "fornecedor": fornecedor,
                "preco": preco,
                "em_promocao": em_promocao,
            }
        )

    return produtos


def obter_proxima_pagina(html: str, url_atual: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    proxima_pagina = soup.select_one("nav.paginacao a.proxima")

    if proxima_pagina:
        return urljoin(url_atual, proxima_pagina["href"])
    return None


def salvar_catalogo(produtos: list[dict[str, str]]) -> None:
    caminho = SAIDA_DIR / "catalogo.csv"
    SAIDA_DIR.mkdir(parents=True, exist_ok=True)
    produtos_ordenados = sorted(produtos, key=lambda x: (x["sku"], x["nome"]))
    with open(caminho, mode="w", encoding="utf-8", newline="") as arquivo:
        campos = ["sku", "nome", "fornecedor", "preco", "em_promocao"]
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        for produto in produtos_ordenados:
            escritor.writerow(produto)


def executar_catalogo() -> None:
    config = carregar_config()
    url_catalogo = config["CATALOGO_URL"]
    user_agent = f"{config['BOT_NAME']}/1.0 (RA {config['RA_ALUNO']})"

    rp, crawl_delay = configurar_robots(url_catalogo, user_agent)
    produtos_coletados = []
    url_atual = url_catalogo

    while url_atual:
        if not rp.can_fetch(user_agent, url_atual):
            logging.warning(
                f"User-Agent '{user_agent}' não tem permissão para acessar "
                f"{url_atual}. Pulando página."
            )
            break

        try:
            response = requests.get(
                url_atual,
                headers={"User-Agent": user_agent},
                timeout=config["TIMEOUT_SEGUNDOS"],
            )
            response.raise_for_status()
        except requests.RequestException as e:
            logging.error(f"Erro ao acessar {url_atual}: {e}")
            break

        produtos_pagina = extrair_produtos_pagina(response.text)
        produtos_coletados.extend(produtos_pagina)

        url_atual = obter_proxima_pagina(response.text, url_atual)
        if url_atual:
            time.sleep(crawl_delay)

    salvar_catalogo(produtos_coletados)
    logging.info(
        f"Coleta de catálogo concluída. Total de produtos coletados: {len(produtos_coletados)}"
    )
