"""Fixtures compartilhadas entre os testes."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from vendas_cli.parser import Venda


@pytest.fixture
def vendas_exemplo() -> list[Venda]:
    """Lista de vendas usada nos testes de core e output."""
    return [
        Venda("Camiseta", 3, 49.90, date(2025, 1, 15)),
        Venda("Calça", 2, 99.90, date(2025, 2, 10)),
        Venda("Camiseta", 1, 49.90, date(2025, 3, 5)),
        Venda("Tênis", 1, 199.90, date(2025, 4, 20)),
    ]


@pytest.fixture
def csv_com_data(tmp_path: Path) -> Path:
    """Cria um CSV temporario (UTF-8) com coluna de data."""
    arquivo = tmp_path / "vendas.csv"
    arquivo.write_text(
        "produto,quantidade,preco_unitario,data\n"
        "Camiseta,3,49.90,2025-01-15\n"
        "Calça,2,99.90,2025-02-10\n"
        "Tênis,1,199.90,2025-04-20\n",
        encoding="utf-8",
    )
    return arquivo


@pytest.fixture
def csv_sem_data(tmp_path: Path) -> Path:
    """Cria um CSV temporario (latin-1) sem coluna de data."""
    arquivo = tmp_path / "vendas_latin1.csv"
    arquivo.write_text(
        "produto,quantidade,preco_unitario\nCamiseta,3,49.90\nCalça,2,99.90\n",
        encoding="latin-1",
    )
    return arquivo
