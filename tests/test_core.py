"""Testes do modulo core."""

from __future__ import annotations

from datetime import date

import pytest

from vendas_cli.core import (
    filtrar_por_data,
    gerar_relatorio,
    produto_maior_faturamento,
    produto_mais_vendido,
    total_por_produto,
    valor_total,
)
from vendas_cli.parser import Venda


def test_total_por_produto_agrega_e_ordena_por_faturamento(vendas_exemplo):
    resumos = total_por_produto(vendas_exemplo)
    # Ordenacao por valor total (desc): Tenis (199.90) lidera.
    assert resumos[0].produto == "Tênis"
    assert resumos[0].valor_total == pytest.approx(199.90)


def test_total_por_produto_calcula_preco_medio_e_percentual(vendas_exemplo):
    resumos = total_por_produto(vendas_exemplo)
    camiseta = next(r for r in resumos if r.produto == "Camiseta")
    assert camiseta.quantidade_total == 4
    assert camiseta.valor_total == pytest.approx(199.60)
    assert camiseta.preco_medio == pytest.approx(49.90)
    # 199.60 / 599.30 * 100 ~= 33.3%
    assert camiseta.percentual_faturamento == pytest.approx(33.3, abs=0.1)


def test_soma_dos_percentuais_proxima_de_cem(vendas_exemplo):
    resumos = total_por_produto(vendas_exemplo)
    assert sum(r.percentual_faturamento for r in resumos) == pytest.approx(100, abs=0.5)


def test_valor_total(vendas_exemplo):
    # 3*49.90 + 2*99.90 + 1*49.90 + 1*199.90 = 599.30
    assert valor_total(vendas_exemplo) == pytest.approx(599.30)


def test_produto_mais_vendido(vendas_exemplo):
    resumos = total_por_produto(vendas_exemplo)
    assert produto_mais_vendido(resumos) == "Camiseta"


def test_produto_maior_faturamento(vendas_exemplo):
    resumos = total_por_produto(vendas_exemplo)
    assert produto_maior_faturamento(resumos) == "Tênis"


def test_produto_mais_vendido_lista_vazia():
    assert produto_mais_vendido([]) is None


def test_produto_maior_faturamento_lista_vazia():
    assert produto_maior_faturamento([]) is None


def test_ordenacao_empate_por_nome():
    vendas = [Venda("Beta", 1, 5.0), Venda("Alfa", 1, 5.0)]
    resumos = total_por_produto(vendas)
    assert [r.produto for r in resumos] == ["Alfa", "Beta"]


def test_filtrar_por_data_intervalo(vendas_exemplo):
    filtradas = filtrar_por_data(
        vendas_exemplo, inicio=date(2025, 2, 1), fim=date(2025, 3, 31)
    )
    assert {v.produto for v in filtradas} == {"Calça", "Camiseta"}
    assert len(filtradas) == 2


def test_filtrar_apenas_inicio(vendas_exemplo):
    filtradas = filtrar_por_data(vendas_exemplo, inicio=date(2025, 4, 1))
    assert {v.produto for v in filtradas} == {"Tênis"}


def test_filtrar_apenas_fim(vendas_exemplo):
    filtradas = filtrar_por_data(vendas_exemplo, fim=date(2025, 1, 31))
    assert {v.produto for v in filtradas} == {"Camiseta"}


def test_filtrar_sem_limites_retorna_tudo(vendas_exemplo):
    assert filtrar_por_data(vendas_exemplo) == vendas_exemplo


def test_filtrar_intervalo_invertido_lanca(vendas_exemplo):
    with pytest.raises(ValueError, match="posterior"):
        filtrar_por_data(vendas_exemplo, inicio=date(2025, 5, 1), fim=date(2025, 1, 1))


def test_filtrar_ignora_vendas_sem_data(caplog):
    vendas = [Venda("X", 1, 1.0, None), Venda("Y", 1, 1.0, date(2025, 1, 1))]
    filtradas = filtrar_por_data(vendas, inicio=date(2025, 1, 1))
    assert {v.produto for v in filtradas} == {"Y"}


def test_gerar_relatorio_completo(vendas_exemplo):
    relatorio = gerar_relatorio(vendas_exemplo)
    assert relatorio.total_vendas == 4
    assert relatorio.total_itens == 7  # 3 + 2 + 1 + 1
    assert relatorio.produtos_distintos == 3
    assert relatorio.produto_mais_vendido == "Camiseta"
    assert relatorio.produto_maior_faturamento == "Tênis"
    assert relatorio.valor_total_geral == pytest.approx(599.30)
    assert relatorio.ticket_medio == pytest.approx(149.82, abs=0.01)
    assert relatorio.preco_medio_item == pytest.approx(85.61, abs=0.01)
    assert relatorio.data_inicial == date(2025, 1, 15)
    assert relatorio.data_final == date(2025, 4, 20)
    assert len(relatorio.por_produto) == 3


def test_gerar_relatorio_vazio():
    relatorio = gerar_relatorio([])
    assert relatorio.total_vendas == 0
    assert relatorio.total_itens == 0
    assert relatorio.produtos_distintos == 0
    assert relatorio.produto_mais_vendido is None
    assert relatorio.produto_maior_faturamento is None
    assert relatorio.valor_total_geral == 0.0
    assert relatorio.ticket_medio == 0.0
    assert relatorio.preco_medio_item == 0.0
    assert relatorio.data_inicial is None


def test_gerar_relatorio_sem_datas():
    vendas = [Venda("X", 1, 10.0, None)]
    relatorio = gerar_relatorio(vendas)
    assert relatorio.data_inicial is None
    assert relatorio.data_final is None
