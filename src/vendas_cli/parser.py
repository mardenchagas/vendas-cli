"""Modulo de leitura e validacao do CSV de vendas.

Responsavel por transformar um arquivo CSV em uma lista de objetos `Venda`
fortemente tipados, lidando com encoding, colunas ausentes e valores invalidos.
"""

from __future__ import annotations

import csv
import logging
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

logger = logging.getLogger(__name__)

COLUNAS_OBRIGATORIAS: tuple[str, ...] = ("produto", "quantidade", "preco_unitario")

# A coluna de data e opcional; aceita alguns nomes comuns.
COLUNAS_DATA: tuple[str, ...] = ("data", "data_venda", "date")
FORMATOS_DATA: tuple[str, ...] = ("%Y-%m-%d", "%d/%m/%Y")

# utf-8-sig ja cobre utf-8 puro; latin-1 pega os CSVs antigos do Excel.
ENCODINGS: tuple[str, ...] = ("utf-8-sig", "latin-1")


class ErroDeParsing(Exception):
    """Erro de leitura/validacao do CSV de vendas."""


@dataclass(frozen=True)
class Venda:
    """Representa uma unica linha de venda do CSV."""

    produto: str
    quantidade: int
    preco_unitario: float
    data: date | None = None

    @property
    def total(self) -> float:
        return self.quantidade * self.preco_unitario


def parse_data(valor: str) -> date | None:
    """Converte a string em date. Vazio vira None; formato invalido levanta ValueError."""
    valor = valor.strip()
    if not valor:
        return None
    for formato in FORMATOS_DATA:
        try:
            return datetime.strptime(valor, formato).date()
        except ValueError:
            continue
    raise ValueError(
        f"data inválida: {valor!r} (formatos aceitos: {', '.join(FORMATOS_DATA)})"
    )


def _ler_texto(caminho: Path) -> str:
    """Le o arquivo tentando os encodings suportados, na ordem."""
    ultimo_erro: UnicodeDecodeError | None = None
    for encoding in ENCODINGS:
        try:
            texto = caminho.read_text(encoding=encoding)
            logger.debug("Arquivo lido com encoding %s", encoding)
            return texto
        except UnicodeDecodeError as exc:
            ultimo_erro = exc
            logger.debug("Falha ao ler com encoding %s", encoding)
    raise ErroDeParsing(
        f"não foi possível decodificar {caminho} com os encodings {ENCODINGS}"
    ) from ultimo_erro


def _detectar_coluna_data(cabecalho: Iterable[str]) -> str | None:
    """Retorna o nome da coluna de data presente no cabecalho, se houver."""
    nomes = {c.lower() for c in cabecalho}
    for candidata in COLUNAS_DATA:
        if candidata in nomes:
            return candidata
    return None


def _validar_cabecalho(cabecalho: Iterable[str] | None) -> None:
    """Garante que todas as colunas obrigatorias estao presentes."""
    if cabecalho is None:
        raise ErroDeParsing("arquivo CSV vazio ou sem cabeçalho")
    presentes = {c.lower() for c in cabecalho}
    faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in presentes]
    if faltando:
        raise ErroDeParsing(
            f"colunas obrigatórias ausentes no CSV: {', '.join(faltando)}"
        )


def carregar_vendas(caminho: str | Path) -> list[Venda]:
    """Le o CSV e devolve as vendas validas.

    Linhas invalidas sao logadas e ignoradas (nao interrompem a leitura).
    """
    caminho = Path(caminho)
    if not caminho.is_file():
        raise ErroDeParsing(f"arquivo não encontrado: {caminho}")

    texto = _ler_texto(caminho)
    leitor = csv.DictReader(texto.splitlines())
    _validar_cabecalho(leitor.fieldnames)

    coluna_data = _detectar_coluna_data(leitor.fieldnames or [])
    if coluna_data is None:
        logger.info("Nenhuma coluna de data encontrada; filtros de data inativos.")

    vendas: list[Venda] = []
    for numero_linha, linha in enumerate(leitor, start=2):
        try:
            venda = _linha_para_venda(linha, coluna_data)
        except (ValueError, KeyError) as exc:
            logger.warning("Linha %d ignorada: %s", numero_linha, exc)
            continue
        vendas.append(venda)

    logger.info("%d venda(s) carregada(s) de %s", len(vendas), caminho)
    if not vendas:
        logger.warning("Nenhuma venda válida encontrada no arquivo.")
    return vendas


def _linha_para_venda(linha: dict[str, str], coluna_data: str | None) -> Venda:
    produto = (linha.get("produto") or "").strip()
    if not produto:
        raise ValueError("produto vazio")

    quantidade = int((linha.get("quantidade") or "").strip())
    if quantidade < 0:
        raise ValueError(f"quantidade negativa: {quantidade}")

    preco_unitario = float((linha.get("preco_unitario") or "").strip())
    if preco_unitario < 0:
        raise ValueError(f"preco_unitario negativo: {preco_unitario}")

    data = parse_data(linha[coluna_data]) if coluna_data else None

    return Venda(
        produto=produto,
        quantidade=quantidade,
        preco_unitario=preco_unitario,
        data=data,
    )
