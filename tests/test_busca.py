"""Testes automatizados (item 7 do enunciado).

Rodar na pasta do projeto:  python -m pytest
"""

import pytest

import busca
from corpus import ler_texto
from kmp import kmp_search, prefix_function
from locate import localizar
from naive import naive_search


# ---------------------------------------------------------------------------
# Função auxiliar: busca com qualquer um dos dois algoritmos
# ---------------------------------------------------------------------------
def buscar(algoritmo, padrao, texto):
    if algoritmo == "kmp":
        pi, _ = prefix_function(padrao)
        ocorrencias, _ = kmp_search(padrao, texto, pi)
    else:
        ocorrencias, _ = naive_search(padrao, texto)
    return ocorrencias


# Todo teste que recebe "alg" roda DUAS vezes: uma com cada algoritmo.
@pytest.fixture(params=["naive", "kmp"])
def alg(request):
    return request.param


# ---------------------------------------------------------------------------
# Tabela do item 7
# ---------------------------------------------------------------------------

# Texto vazio; padrão maior que o texto -> nenhuma ocorrência
def test_texto_vazio(alg):
    assert buscar(alg, "a", "") == []


def test_padrao_maior_que_texto(alg):
    assert buscar(alg, "abcd", "abc") == []


# Padrão vazio -> consulta rejeitada de forma explícita
def test_padrao_vazio_rejeitado(alg, capsys):
    codigo = busca.comando_search("", alg)
    saida = capsys.readouterr().out
    assert codigo == 2
    assert "não pode ser vazio" in saida


def test_padrao_com_quebra_de_linha_rejeitado(alg, capsys):
    assert busca.comando_search("a\nb", alg) == 2


# Padrão igual ao texto; padrão de um caractere -> localização correta
def test_padrao_igual_ao_texto(alg):
    assert buscar(alg, "import os", "import os") == [0]


def test_padrao_de_um_caractere(alg):
    assert buscar(alg, "a", "banana") == [1, 3, 5]


# Ocorrências sobrepostas -> todas as posições válidas
def test_sobrepostas_exemplo_do_enunciado(alg):
    assert buscar(alg, "ABA", "ABABABA") == [0, 2, 4]


def test_sobrepostas_mesma_letra(alg):
    assert buscar(alg, "aa", "aaaaa") == [0, 1, 2, 3]


# Prefixos e sufixos repetidos -> localização correta após falhas parciais
def test_prefixos_e_sufixos_repetidos(alg):
    assert buscar(alg, "AABAAA", "AABAABAAAA") == [3]
    assert buscar(alg, "ABABACA", "ABABABACABA") == [2]
    assert buscar(alg, "abcabd", "abcabcabd") == [3]


def test_funcao_prefixo():
    assert prefix_function("ABABACA")[0] == [0, 0, 1, 2, 3, 0, 1]
    assert prefix_function("AABAAA")[0] == [0, 1, 0, 1, 2, 2]
    assert prefix_function("aaaa")[0] == [0, 1, 2, 3]
    assert prefix_function("abcd")[0] == [0, 0, 0, 0]


# Padrão ausente; diferença de caixa -> nenhuma ocorrência indevida
def test_padrao_ausente(alg):
    assert buscar(alg, "xyz", "abcabcabc") == []


def test_diferenca_de_caixa(alg):
    assert buscar(alg, "Import", "import os") == []
    assert buscar(alg, "import", "Import os\nimport sys") == [10]


# Espaços, pontuação e acentos -> correspondência literal e colunas corretas
def test_espacos_e_pontuacao(alg):
    assert buscar(alg, "  ", "a  b, c;  d") == [1, 8]
    assert buscar(alg, ", c;", "a  b, c;  d") == [4]
    assert buscar(alg, "a.c", "abc") == []          # "." é literal, não curinga


def test_acentos(alg):
    texto = "olá\nConfiguração: ação"
    posicoes = buscar(alg, "ação", texto)
    # coluna em caracteres (ç e ã contam 1), não em bytes
    assert localizar(texto, posicoes) == [
        (2, 9, "Configuração: ação"),
        (2, 15, "Configuração: ação"),
    ]
    assert buscar(alg, "acao", texto) == []          # sem normalização


# Arquivos e repositórios distintos -> reinicialização do estado; agregação
def test_ocorrencia_nao_atravessa_arquivos(alg):
    # "xxAB" + "Ayy" juntos formariam "ABA", mas são arquivos separados
    assert buscar(alg, "ABA", "xxAB") == []
    assert buscar(alg, "ABA", "Ayy") == []


def test_agregacao_por_arquivo_repositorio_e_geral(alg, capsys, monkeypatch):
    # corpus falso: substitui o cadastro e a leitura dos repositórios
    repos_falsos = {
        "org/demo": ([("exemplo.txt", "ABABABA"),
                      ("outro.txt", "nada"),
                      ("x.txt", "ABA\nABA")], {"binário": 1}),
        "org/vazio": ([("y.txt", "zzz")], {}),
    }
    monkeypatch.setattr(busca, "ler_cadastro",
                        lambda: [{"id": r, "pasta": r} for r in repos_falsos])
    monkeypatch.setattr(busca, "carregar_repositorio",
                        lambda pasta: repos_falsos[pasta])

    assert busca.comando_search("ABA", alg) == 0
    saida = capsys.readouterr().out
    assert "org/demo:exemplo.txt:1:1: ABABABA" in saida
    assert "org/demo:exemplo.txt:1:5: ABABABA" in saida
    assert "Total exemplo.txt: 3" in saida
    assert "Total x.txt: 2" in saida
    assert "Total org/demo: 5" in saida
    assert "Total org/vazio: 0" in saida            # inclusive quando é zero
    assert "Total geral: 5" in saida
    assert "Arquivos pesquisados: 4" in saida
    assert "Arquivos ignorados: 1" in saida


# ---------------------------------------------------------------------------
# Linha e coluna
# ---------------------------------------------------------------------------
def test_localizar_varias_linhas_e_crlf():
    assert localizar("abc\r\nxx abc", [0, 8]) == [(1, 1, "abc"), (2, 4, "xx abc")]


# ---------------------------------------------------------------------------
# Contagem de comparações
# ---------------------------------------------------------------------------
def test_contagem_exata():
    assert naive_search("ABA", "ABABABA") == ([0, 2, 4], 11)
    pi, pre = prefix_function("ABA")
    assert pre == 2
    assert kmp_search("ABA", "ABABABA", pi) == ([0, 2, 4], 7)


def test_pior_caso():
    n, m = 200, 10
    texto = "a" * n
    padrao = "a" * (m - 1) + "b"
    _, c_naive = naive_search(padrao, texto)
    assert c_naive == (n - m + 1) * m                 # pior caso exato do ingênuo
    pi, pre = prefix_function(padrao)
    _, c_kmp = kmp_search(padrao, texto, pi)
    assert pre <= 2 * (m - 1)                         # limite do pré-processamento
    assert c_kmp <= 2 * n                             # limite da busca


# ---------------------------------------------------------------------------
# Os dois algoritmos produzem o MESMO conjunto de ocorrências
# ---------------------------------------------------------------------------
def test_algoritmos_concordam_em_muitos_casos():
    import random
    rng = random.Random(42)
    for _ in range(2000):
        texto = "".join(rng.choice("ab") for _ in range(rng.randint(0, 30)))
        padrao = "".join(rng.choice("ab") for _ in range(rng.randint(1, 5)))
        assert buscar("naive", padrao, texto) == buscar("kmp", padrao, texto)


# ---------------------------------------------------------------------------
# Leitura de arquivos (binário, não UTF-8, BOM)
# ---------------------------------------------------------------------------
def test_leitura_de_arquivos(tmp_path):
    (tmp_path / "ok.py").write_text("import os", encoding="utf-8")
    (tmp_path / "img.bin").write_bytes(b"\x00\x01\x02")
    (tmp_path / "latin1.txt").write_bytes("ação".encode("latin-1"))
    (tmp_path / "bom.txt").write_bytes("﻿import os".encode("utf-8"))

    assert ler_texto(tmp_path / "ok.py") == ("import os", None)
    assert ler_texto(tmp_path / "img.bin") == (None, "binário")
    assert ler_texto(tmp_path / "latin1.txt") == (None, "não UTF-8")
    assert ler_texto(tmp_path / "bom.txt") == ("import os", None)
