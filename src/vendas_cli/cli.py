"""Ponto de entrada da CLI `vendas-cli`."""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Sequence
from datetime import date

from . import __version__
from .core import filtrar_por_data, gerar_relatorio
from .output import formatar
from .parser import ErroDeParsing, carregar_vendas, parse_data

logger = logging.getLogger("vendas_cli")


# Usado como type= no argparse para validar as datas de --start/--end.
def _data_cli(valor: str) -> date:
    parsed = parse_data(valor)
    if parsed is None:
        raise argparse.ArgumentTypeError("data vazia")
    return parsed


def construir_parser() -> argparse.ArgumentParser:
    """Cria e configura o parser de argumentos da CLI."""
    parser = argparse.ArgumentParser(
        prog="vendas-cli",
        description="Processa um CSV de vendas e gera relatórios em texto ou JSON.",
    )
    parser.add_argument("arquivo", help="caminho do arquivo CSV de vendas")
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="formato da saída (padrão: text)",
    )
    parser.add_argument(
        "--start",
        type=_data_cli,
        metavar="AAAA-MM-DD",
        help="data inicial do intervalo (inclusivo)",
    )
    parser.add_argument(
        "--end",
        type=_data_cli,
        metavar="AAAA-MM-DD",
        help="data final do intervalo (inclusivo)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="ativa logs detalhados (nível DEBUG)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def _configurar_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(levelname)s: %(message)s",
        stream=sys.stderr,
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Fluxo principal da CLI. Retorna o codigo de saida (0 = ok, 2 = erro)."""
    args = construir_parser().parse_args(argv)
    _configurar_logging(args.verbose)

    try:
        vendas = carregar_vendas(args.arquivo)
        vendas = filtrar_por_data(vendas, inicio=args.start, fim=args.end)
        relatorio = gerar_relatorio(vendas)
        saida = formatar(relatorio, args.format)
    except ErroDeParsing as exc:
        logger.error("Falha ao ler o arquivo: %s", exc)
        return 2
    except ValueError as exc:
        logger.error("Parâmetro inválido: %s", exc)
        return 2

    print(saida)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
