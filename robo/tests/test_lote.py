
import pytest

from modules.lote import (
    normalizar_valor,
    validar_cnpj,
    normalizar_vencimento,
    decidir_lote
)


CNPJ_VALIDO = "11.222.333/0001-81"


@pytest.mark.parametrize(
    "entrada, esperado",
    [
        ("1.250,00", 1250.0),
        ("R$ 12.500,00", 12500.0),
        ("830.40", 830.40),
        ("450,9", 450.9),
        ("", None),
        ("abc", None),
        ("NaN", None),
        ("inf", None),
        ("-100,00", -100.0),
    ]
)
def test_normalizar_valor(entrada, esperado):
    assert normalizar_valor(entrada) == esperado


@pytest.mark.parametrize(
    "entrada",
    [
        "11222333000181",
        "11.222.333/0001-81",
    ]
)
def test_cnpj_valido(entrada):
    valido, cnpj = validar_cnpj(entrada)

    assert valido is True
    assert cnpj == CNPJ_VALIDO


@pytest.mark.parametrize(
    "entrada",
    [
        "11.222.333/0001-80",
        "123456",
        "00000000000000",
        "11111111111111",
    ]
)
def test_cnpj_invalido(entrada):
    valido, cnpj = validar_cnpj(entrada)

    assert valido is False
    assert cnpj == entrada.strip()


@pytest.mark.parametrize(
    "entrada, esperado",
    [
        ("12/12/2026", "12/12/2026"),
        ("2026-12-12", "12/12/2026"),
        (" 2026-12-12 ", "12/12/2026"),
    ]
)
def test_normalizar_vencimento(entrada, esperado):
    assert normalizar_vencimento(entrada) == esperado


def test_vencimento_invalido():
    with pytest.raises(ValueError):
        normalizar_vencimento("31/02/2026")


def test_break_erro_critico():
    registros = [
        {
            "id_pagamento": "001",
            "cnpj": CNPJ_VALIDO,
            "valor": "100,00",
            "vencimento": "12/12/2026"
        },
        {
            "id_pagamento": "002",
            "cnpj": CNPJ_VALIDO,
            "valor": "0",
            "vencimento": "12/12/2026"
        },
        {
            "id_pagamento": "003",
            "cnpj": CNPJ_VALIDO,
            "valor": "200,00",
            "vencimento": "12/12/2026"
        }
    ]

    resultado = decidir_lote(
        registros,
        {},
        5000,
        1000
    )

    assert resultado[0]["status"] == "APROVADO"
    assert resultado[1]["status"] == "ERRO_CRITICO"
    assert resultado[2]["status"] == "NAO_PROCESSADO"
    assert resultado[1]["cnpj"] == ""
    assert resultado[2]["valor"] == ""


def test_valor_negativo():
    registros = [
        {
            "id_pagamento": "001",
            "cnpj": CNPJ_VALIDO,
            "valor": "-50,00",
            "vencimento": "12/12/2026"
        }
    ]

    resultado = decidir_lote(registros, {}, 5000, 1000)

    assert resultado[0]["status"] == "ERRO_CRITICO"


def test_valor_invalido():
    registros = [
        {
            "id_pagamento": "001",
            "cnpj": CNPJ_VALIDO,
            "valor": "abc",
            "vencimento": "12/12/2026"
        }
    ]

    resultado = decidir_lote(registros, {}, 5000, 1000)

    assert resultado[0]["status"] == "ERRO_CRITICO"


def test_limite_alcada():
    registros = [
        {
            "id_pagamento": "001",
            "cnpj": CNPJ_VALIDO,
            "valor": "1500,00",
            "vencimento": "12/12/2026"
        }
    ]

    resultado = decidir_lote(registros, {}, 1000, 500)

    assert resultado[0]["status"] == "AUDITORIA"


def test_mudanca_limite_alcada():
    registros = [
        {
            "id_pagamento": "001",
            "cnpj": CNPJ_VALIDO,
            "valor": "1500,00",
            "vencimento": "12/12/2026"
        }
    ]

    resultado = decidir_lote(registros, {}, 2000, 500)

    assert resultado[0]["status"] == "APROVADO"


def test_limite_marketing():
    registros = [
        {
            "id_pagamento": "001",
            "cnpj": CNPJ_VALIDO,
            "valor": "800,00",
            "vencimento": "12/12/2026"
        }
    ]

    fornecedores = {
        CNPJ_VALIDO: "Marketing"
    }

    resultado = decidir_lote(
        registros,
        fornecedores,
        2000,
        500
    )

    assert resultado[0]["status"] == "AUDITORIA"


def test_marketing_dentro_limite():
    registros = [
        {
            "id_pagamento": "001",
            "cnpj": CNPJ_VALIDO,
            "valor": "400,00",
            "vencimento": "12/12/2026"
        }
    ]

    fornecedores = {
        CNPJ_VALIDO: "Marketing"
    }

    resultado = decidir_lote(
        registros,
        fornecedores,
        2000,
        500
    )

    assert resultado[0]["status"] == "APROVADO"


def test_fornecedor_sem_cadastro():
    registros = [
        {
            "id_pagamento": "001",
            "cnpj": CNPJ_VALIDO,
            "valor": "400,00",
            "vencimento": "12/12/2026"
        }
    ]

    resultado = decidir_lote(
        registros,
        {},
        2000,
        500
    )

    assert resultado[0]["status"] == "APROVADO"
