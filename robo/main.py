import logging
import sys
from logging.handlers import RotatingFileHandler
from config.settings import SAIDA_DIR, ESTADO_DIR, exibir_config
from modules.lote import executar_lote
from modules.desktop import executar_desktop
from modules.catalogo import executar_catalogo
from modules.faturas import executar_faturas
from modules.erp import executar_erp
from modules.email import executar_email
from modules.portal import executar_portal

(SAIDA_DIR / "logs").mkdir(parents=True, exist_ok=True)

handler_arquivo = RotatingFileHandler(
    SAIDA_DIR / "logs" / "robo.log", maxBytes=1_048_576, backupCount=3, encoding="utf-8"
)

handler_console = logging.StreamHandler()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(threadName)s | %(message)s",
    handlers=[handler_arquivo, handler_console],
)


def executar_tudo() -> None:
    executar_lote()
    executar_catalogo()
    executar_faturas()
    executar_erp()
    executar_portal()
    executar_email()


COMANDOS = {
    "config": exibir_config,
    "lote": executar_lote,
    "desktop": executar_desktop,
    "catalogo": executar_catalogo,
    "faturas": executar_faturas,
    "erp": executar_erp,
    "email": executar_email,
    "portal": executar_portal,
    "tudo": executar_tudo,
}


def main() -> None:
    args = sys.argv[1:]

    if "--limpar-estado" in args:
        args.remove("--limpar-estado")
        (ESTADO_DIR / "estado.json").unlink(missing_ok=True)

    if args:
        cmd = args[0].lower()

        if cmd not in COMANDOS:
            logging.error("Comando desconhecido: %s", cmd)
            sys.exit(1)

        try:
            COMANDOS[cmd]()
            sys.exit(0)

        except Exception as exc:
            logging.exception("Falha ao executar o comando: %s", exc)
            sys.exit(1)
    else:
        opcoes = list(COMANDOS.keys())
        while True:
            print("=====MENU ROBO=====")
            for i, opcao in enumerate(opcoes, start=1):
                print(f"{i}. {opcao}")
            print("0. Sair")
            escolha = input("Escolha uma opção: ").strip()
            if escolha == "0":
                sys.exit(0)
            elif escolha.isdigit() and 1 <= int(escolha) <= len(opcoes):
                cmd = opcoes[int(escolha) - 1]
                try:
                    COMANDOS[cmd]()
                except Exception as exc:
                    logging.exception("Falha ao executar o comando: %s", exc)
            else:
                logging.error("Opção inválida.")


if __name__ == "__main__":
    main()
