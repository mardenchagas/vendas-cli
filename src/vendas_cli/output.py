"""Modulo de formatacao da saida do relatorio (texto ou JSON)."""

from __future__ import annotations

import json
from datetime import date
from typing import Any

from .core import Relatorio

# Largura maxima (em caracteres) da barra do grafico de faturamento.
LARGURA_BARRA = 24


def _formatar_moeda(valor: float) -> str:
    """Formata um valor float como moeda em padrao brasileiro (R$ 1.234,56)."""
    inteiro = f"{valor:,.2f}"
    inteiro = inteiro.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {inteiro}"


def _formatar_data(valor: date | None) -> str | None:
    return valor.isoformat() if valor is not None else None


def _barra(percentual: float) -> str:
    preenchido = round(percentual / 100 * LARGURA_BARRA)
    return "█" * preenchido + "·" * (LARGURA_BARRA - preenchido)


def como_dict(relatorio: Relatorio) -> dict[str, Any]:
    """Converte o relatorio em um dicionario serializavel (usado no JSON)."""
    return {
        "resumo": {
            "total_vendas": relatorio.total_vendas,
            "total_itens": relatorio.total_itens,
            "produtos_distintos": relatorio.produtos_distintos,
            "valor_total_geral": relatorio.valor_total_geral,
            "ticket_medio": relatorio.ticket_medio,
            "preco_medio_item": relatorio.preco_medio_item,
            "produto_mais_vendido": relatorio.produto_mais_vendido,
            "produto_maior_faturamento": relatorio.produto_maior_faturamento,
            "data_inicial": _formatar_data(relatorio.data_inicial),
            "data_final": _formatar_data(relatorio.data_final),
        },
        "por_produto": [
            {
                "produto": r.produto,
                "quantidade_total": r.quantidade_total,
                "valor_total": r.valor_total,
                "preco_medio": r.preco_medio,
                "percentual_faturamento": r.percentual_faturamento,
            }
            for r in relatorio.por_produto
        ],
    }


def formatar_json(relatorio: Relatorio) -> str:
    """Formata o relatorio como JSON identado e legivel."""
    return json.dumps(como_dict(relatorio), ensure_ascii=False, indent=2)


def _formatar_periodo(relatorio: Relatorio) -> str:
    """Descreve o periodo coberto pelas vendas em texto."""
    if relatorio.data_inicial is None or relatorio.data_final is None:
        return "(sem datas no arquivo)"
    if relatorio.data_inicial == relatorio.data_final:
        return relatorio.data_inicial.isoformat()
    return f"{relatorio.data_inicial.isoformat()} a {relatorio.data_final.isoformat()}"


def formatar_texto(relatorio: Relatorio) -> str:
    """Formata o relatorio como tabela de texto legivel no terminal."""
    if not relatorio.por_produto:
        return "Nenhuma venda encontrada para os critérios informados."

    largura_produto = max(
        len("Produto"),
        max(len(r.produto) for r in relatorio.por_produto),
    )
    cabecalho = (
        f"{'Produto':<{largura_produto}}  {'Qtd':>4}  {'Valor total':>14}  "
        f"{'Pr.médio':>10}  {'%':>6}  Faturamento"
    )
    separador = "-" * len(cabecalho)

    linhas = [
        "=" * len(cabecalho),
        "RELATÓRIO DE VENDAS".center(len(cabecalho)),
        "=" * len(cabecalho),
        cabecalho,
        separador,
    ]
    for r in relatorio.por_produto:
        linhas.append(
            f"{r.produto:<{largura_produto}}  {r.quantidade_total:>4}  "
            f"{_formatar_moeda(r.valor_total):>14}  "
            f"{_formatar_moeda(r.preco_medio):>10}  "
            f"{r.percentual_faturamento:>5.1f}%  {_barra(r.percentual_faturamento)}"
        )
    linhas.append(separador)
    linhas.append("")
    linhas.append("RESUMO GERAL")
    linhas.append(separador)
    pares = [
        ("Período", _formatar_periodo(relatorio)),
        ("Total de vendas (linhas)", str(relatorio.total_vendas)),
        ("Total de itens vendidos", str(relatorio.total_itens)),
        ("Produtos distintos", str(relatorio.produtos_distintos)),
        ("Valor total geral", _formatar_moeda(relatorio.valor_total_geral)),
        ("Ticket médio por venda", _formatar_moeda(relatorio.ticket_medio)),
        ("Preço médio por item", _formatar_moeda(relatorio.preco_medio_item)),
        ("Produto mais vendido (qtd)", relatorio.produto_mais_vendido or "-"),
        ("Maior faturamento", relatorio.produto_maior_faturamento or "-"),
    ]
    largura_rotulo = max(len(rotulo) for rotulo, _ in pares)
    for rotulo, valor in pares:
        linhas.append(f"{rotulo:<{largura_rotulo}} : {valor}")
    return "\n".join(linhas)


def formatar(relatorio: Relatorio, formato: str) -> str:
    """Despacha a formatacao de acordo com o formato escolhido."""
    if formato == "json":
        return formatar_json(relatorio)
    if formato == "text":
        return formatar_texto(relatorio)
    raise ValueError(f"formato desconhecido: {formato!r}")
