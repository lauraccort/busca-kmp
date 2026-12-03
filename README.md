# busca-kmp

Motor de busca literal em código-fonte de múltiplos repositórios do GitHub, com dois
algoritmos intercambiáveis: busca ingênua e Knuth–Morris–Pratt (KMP). Os dois contam
as comparações entre caracteres (pré-processamento e busca separadamente).

Atividade prática de Algoritmos e Estruturas de Dados — UFRPE.

## Requisitos

- Python 3.10 ou mais recente
- Git instalado e disponível no terminal
- Para os testes: `pytest`; para os gráficos: `matplotlib`

```
python -m pip install pytest matplotlib
```

## Uso

Todos os comandos são executados na pasta do projeto.

```
python busca.py add https://github.com/psf/requests
python busca.py add https://github.com/pallets/flask
python busca.py add https://github.com/pallets/click
python busca.py list
python busca.py search "import os" --algorithm kmp
python busca.py search "import os" --algorithm naive
python busca.py search "import os" -q        # só os totais
```

- `add` clona o repositório (`git clone --depth 1`) em `repos/` e grava o cadastro em
  `cadastro.json`. Repositórios já cadastrados e falhas de clonagem não alteram o cadastro.
- `search` lê apenas as cópias locais: não clona de novo e não usa a Internet.
- Saída: `dono/nome:caminho:linha:coluna: conteúdo da linha`, totais por arquivo, por
  repositório (inclusive zero) e geral, arquivos pesquisados e ignorados, e comparações.
- Um padrão vazio ou com quebra de linha é rejeitado (código de saída 2).

## Testes

```
python -m pytest
```

## Experimentos

Com os repositórios abaixo cadastrados:

```
python experimentos.py
```

Os resultados (CSVs e gráficos) ficam em `resultados/`.

| Repositório | Commit |
| --- | --- |
| https://github.com/psf/requests | 3c7baaa05ab4aa49cc819ce3a819d260de19c157 |
| https://github.com/pallets/flask | 49943b5a94413a530761350f04e896f76e8d620e |
| https://github.com/pallets/click | 08b803cf32ceb2ae6a772c62d5da42757a897d44 |

Para reproduzir exatamente o mesmo corpus, depois do `add`, entre em cada pasta de
`repos/` e rode `git fetch --depth 1 origin <commit>` e `git checkout <commit>`.

## Estrutura

| Arquivo | Conteúdo |
| --- | --- |
| `naive.py` | busca ingênua |
| `kmp.py` | função prefixo e busca KMP |
| `corpus.py` | seleção e leitura dos arquivos versionados |
| `locate.py` | posição → linha, coluna e conteúdo |
| `busca.py` | linha de comando e cadastro |
| `experimentos.py` | séries experimentais e gráficos |
| `tests/test_busca.py` | testes automatizados |
