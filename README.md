# vendas-cli

CLI em Python que processa um arquivo CSV de vendas e gera relatórios ricos,
com saída em **texto** (tabela + gráfico de barras) ou **JSON** e filtro
opcional por intervalo de datas.

### Métricas geradas

**Por produto:** quantidade total, valor total, preço médio por item e
percentual de participação no faturamento (com barra visual no modo texto).

**Resumo geral:** período coberto, total de vendas (linhas), total de itens,
produtos distintos, valor total geral, ticket médio por venda, preço médio por
item, produto mais vendido (por quantidade) e produto de maior faturamento.

Construída apenas com a biblioteca padrão (`csv`, `argparse`, `logging`,
`typing`, `dataclasses`), com tipagem estática, estrutura modular e testes
unitários cobrindo mais de 80% do código.

## Requisitos

- Python 3.10+

## Instalação

```bash
# (opcional, recomendado) criar e ativar um ambiente virtual
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux/macOS
source .venv/bin/activate

# instalar o pacote
pip install .

# para desenvolver/rodar os testes, instale as dependências de dev:
pip install -e ".[dev]"
```

Após a instalação, o comando `vendas-cli` fica disponível no terminal.

## Uso

> Nos exemplos abaixo, `vendas.csv` é apenas um placeholder — use o caminho do
> seu arquivo CSV. Para testar na hora, há um arquivo de exemplo no repositório
> (veja "teste rápido" logo após os exemplos).

```bash
# relatório em texto (formato padrão)
vendas-cli vendas.csv

# alternativa sem instalar o script no PATH:
python -m vendas_cli vendas.csv

# explicitando o formato
vendas-cli vendas.csv --format text

# saída em JSON com filtro por intervalo de datas
vendas-cli vendas.csv --format json --start 2025-01-01 --end 2025-03-31

# logs detalhados (DEBUG)
vendas-cli vendas.csv --verbose
```

Há um arquivo de exemplo no repositório (`vendas_exemplo - python 1.csv`) para
testar rapidamente:

```bash
vendas-cli "vendas_exemplo - python 1.csv" --format json
```

### Argumentos

| Argumento     | Obrigatório | Descrição                                                |
|---------------|-------------|----------------------------------------------------------|
| `arquivo`     | sim         | Caminho do arquivo CSV de vendas.                        |
| `--format`    | não         | `text` (padrão) ou `json`.                               |
| `--start`     | não         | Data inicial do intervalo, inclusiva (`AAAA-MM-DD`).     |
| `--end`       | não         | Data final do intervalo, inclusiva (`AAAA-MM-DD`).       |
| `--verbose`   | não         | Ativa logs em nível DEBUG.                               |
| `--version`   | não         | Mostra a versão e sai.                                   |

## Formato do CSV

O cabeçalho deve conter, no mínimo, as colunas obrigatórias:

```csv
produto,quantidade,preco_unitario
Camiseta,3,49.9
Calça,2,99.9
Camiseta,1,49.9
Tênis,1,199.9
```

- **Colunas obrigatórias:** `produto`, `quantidade`, `preco_unitario`.
- **Coluna de data (opcional):** aceita os nomes `data`, `data_venda` ou `date`.
  Os filtros `--start`/`--end` só atuam quando essa coluna existe (o arquivo de
  exemplo acima não tem datas, então os filtros ficam inativos nele).
- **Formatos de data aceitos:** `AAAA-MM-DD` ou `DD/MM/AAAA`.
- **Encoding:** detectado automaticamente (UTF-8, UTF-8 com BOM ou Latin-1).
- Linhas com valores inválidos (produto vazio, quantidade/preço inválidos ou
  negativos) são registradas em log e **ignoradas**, sem interromper o processamento.

## Arquitetura

O projeto segue o padrão **"thin CLI, fat core"**: a interface de linha de
comando é fina e apenas orquestra, enquanto a lógica de negócio vive em módulos
independentes e testáveis isoladamente.

São **3 módulos de domínio** (`parser`, `core`, `output`) — exatamente os
sugeridos no enunciado — mais **1 módulo de entrada** (`cli`), que não contém
regra de negócio: ele só lê argumentos (`argparse`), configura o `logging` e
encadeia os três módulos de domínio.

```
arquivo.csv ──▶ parser ──▶ core ──▶ output ──▶ stdout
                  │           │         │
              lê/valida    calcula   formata
              (-> Venda)  (Relatorio) (texto/JSON)

                         cli  ──▶  orquestra os três acima
```

Essa separação é deliberada: como `core` e `output` são funções puras (sem I/O
nem efeitos colaterais), elas são testadas diretamente, sem simular a linha de
comando — e a mesma lógica poderia ser reaproveitada fora da CLI (ex.: uma API).

| Módulo | Responsabilidade | Depende de |
|--------|------------------|------------|
| [`parser.py`](src/vendas_cli/parser.py) | Lê o CSV, detecta encoding/coluna de data, valida e tipa cada linha (`Venda`) | — |
| [`core.py`](src/vendas_cli/core.py)     | Filtros por data e cálculos (totais, ticket médio, mais vendido, etc.) | `parser` |
| [`output.py`](src/vendas_cli/output.py) | Formata o relatório em tabela de texto ou JSON | `core` |
| [`cli.py`](src/vendas_cli/cli.py)       | Entrada: `argparse`, `logging` e orquestração (não tem regra de negócio) | todos |

## Estrutura do projeto

```
.
├── src/vendas_cli/
│   ├── __init__.py
│   ├── __main__.py  # permite `python -m vendas_cli`
│   ├── parser.py    # [domínio] leitura, validação e tipagem do CSV
│   ├── core.py      # [domínio] cálculos e filtros (regras de negócio)
│   ├── output.py    # [domínio] formatação da saída (texto/JSON)
│   └── cli.py       # [entrada] interface de linha de comando (argparse + logging)
├── tests/                        # testes unitários e de integração (pytest)
├── vendas_exemplo - python 1.csv # CSV de exemplo
├── pyproject.toml                # empacotamento (comando vendas-cli) + ruff + mypy
├── pytest.ini       # configuração dos testes e cobertura
└── README.md
```

## Testes

```bash
pip install -e ".[dev]"
pytest
```

A suíte falha automaticamente se a cobertura ficar abaixo de 80%
(`--cov-fail-under=80`, configurado em `pytest.ini`).

## Qualidade de código

O projeto usa tipagem estática e está configurado para `ruff` (lint + format)
e `mypy` em modo estrito. As configurações ficam no `pyproject.toml`:

```bash
ruff check src tests     # lint
ruff format src tests    # formatação
mypy                     # checagem de tipos (strict)
```

## Licença

MIT
