"""Testes do modulo output."""

from __future__ import annotations

import json

import pytest

from vendas_cli.core import gerar_relatorio
from vendas_cli.output import como_dict, formatar, formatar_json, formatar_texto


def test_formatar_json_valido(vendas_exemplo):
    relatorio = gerar_relatorio(vendas_exemplo)
    dados = json.loads(formatar_json(relatorio))
    assert dados["resumo"]["total_vendas"] == 4
    assert dados["resumo"]["total_itens"] == 7
    assert dados["resumo"]["produto_mais_vendido"] == "Camiseta"
    assert dados["resumo"]["produto_maior_faturamento"] == "Tênis"
    assert dados["resumo"]["valor_total_geral"] == pytest.approx(599.30)
    assert dados["resumo"]["data_inicial"] == "2025-01-15"
    assert dados["resumo"]["data_final"] == "2025-04-20"
    assert len(dados["por_produto"]) == 3
    assert "preco_medio" in dados["por_produto"][0]
    assert "percentual_faturamento" in dados["por_produto"][0]


def test_como_dict_estrutura(vendas_exemplo):
    dados = como_dict(gerar_relatorio(vendas_exemplo))
    assert set(dados) == {"resumo", "por_produto"}
    assert set(dados["resumo"]) == {
        "total_vendas",
        "total_itens",
        "produtos_distintos",
        "valor_total_geral",
        "ticket_medio",
        "preco_medio_item",
        "produto_mais_vendido",
        "produto_maior_faturamento",
        "data_inicial",
        "data_final",
    }


def test_json_datas_nulas_quando_ausentes():
    from vendas_cli.parser import Venda

    dados = como_dict(gerar_relatorio([Venda("X", 1, 10.0, None)]))
    assert dados["resumo"]["data_inicial"] is None
    assert dados["resumo"]["data_final"] is None


def test_formatar_texto_contem_metricas(vendas_exemplo):
    saida = formatar_texto(gerar_relatorio(vendas_exemplo))
    assert "RELATÓRIO DE VENDAS" in saida
    assert "RESUMO GERAL" in saida
    assert "Camiseta" in saida
    assert "Ticket médio por venda" in saida
    assert "Maior faturamento" in saida
    assert "Total de itens vendidos" in saida
    assert "Período" in saida
    assert "R$" in saida
    # grafico de barras desenhado
    assert "█" in saida or "·" in saida


def test_formatar_texto_periodo_sem_datas():
    from vendas_cli.parser import Venda

    saida = formatar_texto(gerar_relatorio([Venda("X", 1, 10.0, None)]))
    assert "sem datas" in saida


def test_formatar_texto_vazio():
    saida = formatar_texto(gerar_relatorio([]))
    assert "Nenhuma venda" in saida


def test_formatar_dispatch_json(vendas_exemplo):
    relatorio = gerar_relatorio(vendas_exemplo)
    assert formatar(relatorio, "json") == formatar_json(relatorio)


def test_formatar_dispatch_text(vendas_exemplo):
    relatorio = gerar_relatorio(vendas_exemplo)
    assert formatar(relatorio, "text") == formatar_texto(relatorio)


def test_formatar_formato_invalido(vendas_exemplo):
    with pytest.raises(ValueError, match="formato desconhecido"):
        formatar(gerar_relatorio(vendas_exemplo), "xml")
