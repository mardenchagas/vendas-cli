"""Modulo de calculos e regras de negocio sobre as vendas."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date

from .parser import Venda

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ResumoProduto:
    """Resumo agregado de um produto."""

    produto: str
    quantidade_total: int
    valor_total: float
    preco_medio: float
    percentual_faturamento: float


@dataclass
class Relatorio:
    """Relatorio completo gerado a partir de uma lista de vendas."""

    por_produto: list[ResumoProduto] = field(default_factory=list)
    valor_total_geral: float = 0.0
    produto_mais_vendido: str | None = None
    produto_maior_faturamento: str | None = None
    total_vendas: int = 0
    total_itens: int = 0
    produtos_distintos: int = 0
    ticket_medio: float = 0.0
    preco_medio_item: float = 0.0
    data_inicial: date | None = None
    data_final: date | None = None


def filtrar_por_data(
    vendas: list[Venda],
    inicio: date | None = None,
    fim: date | None = None,
) -> list[Venda]:
    """Filtra vendas pelo intervalo de datas [inicio, fim] (inclusivo).

    Vendas sem data sao descartadas quando qualquer limite e informado, pois
    nao ha como posiciona-las no intervalo.
    """
    if inicio is None and fim is None:
        return list(vendas)
    if inicio is not None and fim is not None and inicio > fim:
        raise ValueError(f"data inicial {inicio} é posterior à data final {fim}")

    filtradas: list[Venda] = []
    ignoradas_sem_data = 0
    for venda in vendas:
        if venda.data is None:
            ignoradas_sem_data += 1
            continue
        if inicio is not None and venda.data < inicio:
            continue
        if fim is not None and venda.data > fim:
            continue
        filtradas.append(venda)

    if ignoradas_sem_data:
        logger.warning(
            "%d venda(s) sem data ignoradas pelo filtro de intervalo.",
            ignoradas_sem_data,
        )
    return filtradas


def total_por_produto(vendas: list[Venda]) -> list[ResumoProduto]:
    """Agrega quantidade, valor, preco medio e participacao por produto.

    A lista resultante e ordenada por valor total (desc) e, em empate, pelo
    nome do produto (asc), garantindo saida deterministica.
    """
    quantidades: dict[str, int] = {}
    valores: dict[str, float] = {}
    for venda in vendas:
        quantidades[venda.produto] = quantidades.get(venda.produto, 0) + venda.quantidade
        valores[venda.produto] = valores.get(venda.produto, 0.0) + venda.total

    faturamento_total = sum(valores.values())

    resumos = []
    for produto, quantidade in quantidades.items():
        valor = valores[produto]
        preco_medio = valor / quantidade if quantidade else 0.0
        percentual = (valor / faturamento_total * 100) if faturamento_total else 0.0
        resumos.append(
            ResumoProduto(
                produto=produto,
                quantidade_total=quantidade,
                valor_total=round(valor, 2),
                preco_medio=round(preco_medio, 2),
                percentual_faturamento=round(percentual, 1),
            )
        )

    resumos.sort(key=lambda r: (-r.valor_total, r.produto))
    return resumos


def valor_total(vendas: list[Venda]) -> float:
    """Soma o valor total de todas as vendas."""
    return round(sum(venda.total for venda in vendas), 2)


def produto_mais_vendido(resumos: list[ResumoProduto]) -> str | None:
    """Produto com maior quantidade vendida (None se vazio)."""
    if not resumos:
        return None
    return max(resumos, key=lambda r: r.quantidade_total).produto


def produto_maior_faturamento(resumos: list[ResumoProduto]) -> str | None:
    # resumos ja vem ordenado por valor, entao o primeiro e o que mais faturou.
    return resumos[0].produto if resumos else None


def _periodo(vendas: list[Venda]) -> tuple[date | None, date | None]:
    datas = [v.data for v in vendas if v.data is not None]
    if not datas:
        return None, None
    return min(datas), max(datas)


def gerar_relatorio(vendas: list[Venda]) -> Relatorio:
    """Monta o relatorio completo a partir das vendas fornecidas."""
    resumos = total_por_produto(vendas)
    faturamento = valor_total(vendas)
    total_itens = sum(v.quantidade for v in vendas)
    total_vendas = len(vendas)
    data_inicial, data_final = _periodo(vendas)

    return Relatorio(
        por_produto=resumos,
        valor_total_geral=faturamento,
        produto_mais_vendido=produto_mais_vendido(resumos),
        produto_maior_faturamento=produto_maior_faturamento(resumos),
        total_vendas=total_vendas,
        total_itens=total_itens,
        produtos_distintos=len(resumos),
        ticket_medio=round(faturamento / total_vendas, 2) if total_vendas else 0.0,
        preco_medio_item=round(faturamento / total_itens, 2) if total_itens else 0.0,
        data_inicial=data_inicial,
        data_final=data_final,
    )
