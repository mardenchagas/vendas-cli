"""Testes do modulo parser."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from vendas_cli.parser import (
    ErroDeParsing,
    Venda,
    carregar_vendas,
    parse_data,
)


def test_venda_total():
    assert Venda("X", 3, 10.0).total == 30.0


def test_parse_data_iso():
    assert parse_data("2025-01-15") == date(2025, 1, 15)


def test_parse_data_br():
    assert parse_data("15/01/2025") == date(2025, 1, 15)


def test_parse_data_vazia_retorna_none():
    assert parse_data("   ") is None


def test_parse_data_invalida_lanca():
    with pytest.raises(ValueError):
        parse_data("2025/13/40")


def test_carregar_vendas_com_data(csv_com_data: Path):
    vendas = carregar_vendas(csv_com_data)
    assert len(vendas) == 3
    assert vendas[0] == Venda("Camiseta", 3, 49.90, date(2025, 1, 15))


def test_carregar_vendas_latin1_sem_data(csv_sem_data: Path):
    vendas = carregar_vendas(csv_sem_data)
    assert len(vendas) == 2
    # Encoding latin-1 deve decodificar o cedilha corretamente.
    assert vendas[1].produto == "Calça"
    assert vendas[1].data is None


def test_arquivo_inexistente():
    with pytest.raises(ErroDeParsing, match="não encontrado"):
        carregar_vendas("nao_existe.csv")


def test_colunas_obrigatorias_ausentes(tmp_path: Path):
    arquivo = tmp_path / "ruim.csv"
    arquivo.write_text("produto,quantidade\nX,1\n", encoding="utf-8")
    with pytest.raises(ErroDeParsing, match="ausentes"):
        carregar_vendas(arquivo)


def test_arquivo_vazio(tmp_path: Path):
    arquivo = tmp_path / "vazio.csv"
    arquivo.write_text("", encoding="utf-8")
    with pytest.raises(ErroDeParsing, match="vazio"):
        carregar_vendas(arquivo)


def test_linhas_invalidas_sao_ignoradas(tmp_path: Path, caplog):
    arquivo = tmp_path / "misto.csv"
    arquivo.write_text(
        "produto,quantidade,preco_unitario\n"
        "Camiseta,3,49.90\n"
        ",1,10.0\n"  # produto vazio
        "Calça,abc,10.0\n"  # quantidade invalida
        "Tênis,-1,10.0\n"  # quantidade negativa
        "Boné,2,-5.0\n"  # preco negativo
        "Meia,4,5.0\n",
        encoding="utf-8",
    )
    vendas = carregar_vendas(arquivo)
    produtos = {v.produto for v in vendas}
    assert produtos == {"Camiseta", "Meia"}


def test_csv_sem_linhas_de_dados(tmp_path: Path):
    arquivo = tmp_path / "so_cabecalho.csv"
    arquivo.write_text("produto,quantidade,preco_unitario\n", encoding="utf-8")
    assert carregar_vendas(arquivo) == []
