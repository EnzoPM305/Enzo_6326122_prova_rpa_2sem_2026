import os
from pathlib import Path
from typing import Any
from dotenv import load_dotenv

ROBO_DIR = Path(__file__).resolve().parent.parent
RAIZ_DIR = ROBO_DIR.parent
DADOS_DIR = RAIZ_DIR / "dados"
SAIDA_DIR = ROBO_DIR / "saida"
ESTADO_DIR = ROBO_DIR / "estado"
load_dotenv(ROBO_DIR / ".env", override=False)


def _para_bool(valor: str) -> bool:
    return valor.strip().lower() in {"true", "1", "sim", "yes"}


def carregar_config() -> dict[str, Any]:
    load_dotenv(ROBO_DIR / ".env", override=False)
    return {
        "ROBO_DIR": ROBO_DIR,
        "RAIZ_DIR": RAIZ_DIR,
        "DADOS_DIR": DADOS_DIR,
        "SAIDA_DIR": SAIDA_DIR,
        "ESTADO_DIR": ESTADO_DIR,
        "BOT_NAME": str(os.getenv("BOT_NAME", "ContaFacilBot")),
        "RA_ALUNO": str(os.getenv("RA_ALUNO", "6326122")),
        "MAX_RETRIES": int(os.getenv("MAX_RETRIES", "3")),
        "TIMEOUT_SEGUNDOS": float(os.getenv("TIMEOUT_SEGUNDOS", "10.0")),
        "MODO_PRODUCAO": _para_bool(os.getenv("MODO_PRODUCAO", "False")),
        "LIMITE_ALCADA": float(os.getenv("LIMITE_ALCADA", "10000.00")),
        "LIMITE_MARKETING": float(os.getenv("LIMITE_MARKETING", "5000.00")),
        "PORTAL_URL": str(
            os.getenv("PORTAL_URL", "http://localhost:8000/portal/login.html")
        ),
        "PORTAL_USUARIO": str(os.getenv("PORTAL_USUARIO", "robo.contas")),
        "PORTAL_SENHA": str(os.getenv("PORTAL_SENHA", "")),
        "CATALOGO_URL": str(
            os.getenv("CATALOGO_URL", "http://localhost:8000/catalogo/")
        ),
        "API_COTACAO_URL": str(
            os.getenv("API_COTACAO_URL", "http://localhost:8000/api/cotacao")
        ),
        "API_ERP_URL": str(
            os.getenv("API_ERP_URL", "http://localhost:8000/api/erp/lancamentos")
        ),
        "API_ERP_TOKEN": str(os.getenv("API_ERP_TOKEN", "")),
        "SMTP_HOST": str(os.getenv("SMTP_HOST", "localhost")),
        "SMTP_PORT": int(os.getenv("SMTP_PORT", "1025")),
        "SMTP_USE_TLS": _para_bool(os.getenv("SMTP_USE_TLS", "False")),
        "SMTP_USUARIO": str(os.getenv("SMTP_USUARIO", "robo@contafacil.com.br")),
        "SMTP_SENHA": str(os.getenv("SMTP_SENHA", "")),
        "EMAIL_REMETENTE": str(os.getenv("EMAIL_REMETENTE", "robo@contafacil.com.br")),
        "EMAIL_DESTINATARIO": str(
            os.getenv("EMAIL_DESTINATARIO", "gestor@contafacil.com.br")
        ),
    }


def exibir_config() -> None:
    cfg = carregar_config()
    for chave, valor in cfg.items():
        if any(palavra in chave.upper() for palavra in ("SENHA", "TOKEN", "SECRET")):
            valor_exibido = "****"
        else:
            valor_exibido = valor
        print(f"{chave}: {valor_exibido} ({type(valor).__name__})")
