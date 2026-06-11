"""Testes de integracao da CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from vendas_cli.cli import main


def test_cli_formato_texto(csv_com_data: Path, capsys):
    codigo = main([str(csv_com_data), "--format", "text"])
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "RELATÓRIO DE VENDAS" in saida


def test_cli_formato_json(csv_com_data: Path, capsys):
    codigo = main([str(csv_com_data), "--format", "json"])
    dados = json.loads(capsys.readouterr().out)
    assert codigo == 0
    assert dados["resumo"]["total_vendas"] == 3


def test_cli_filtro_data(csv_com_data: Path, capsys):
    codigo = main(
        [
            str(csv_com_data),
            "--format",
            "json",
            "--start",
            "2025-02-01",
            "--end",
            "2025-03-31",
        ]
    )
    dados = json.loads(capsys.readouterr().out)
    assert codigo == 0
    assert dados["resumo"]["total_vendas"] == 1
    assert dados["resumo"]["produto_mais_vendido"] == "Calça"


def test_cli_arquivo_inexistente(capsys):
    codigo = main(["nao_existe.csv"])
    assert codigo == 2


def test_cli_data_invalida_argparse(csv_com_data: Path):
    with pytest.raises(SystemExit):
        main([str(csv_com_data), "--start", "data-ruim"])


def test_cli_intervalo_invertido(csv_com_data: Path):
    codigo = main([str(csv_com_data), "--start", "2025-12-01", "--end", "2025-01-01"])
    assert codigo == 2


def test_cli_formato_padrao_eh_texto(csv_com_data: Path, capsys):
    codigo = main([str(csv_com_data)])
    assert codigo == 0
    assert "RELATÓRIO DE VENDAS" in capsys.readouterr().out


def test_cli_verbose(csv_com_data: Path, capsys):
    codigo = main([str(csv_com_data), "--verbose"])
    assert codigo == 0
