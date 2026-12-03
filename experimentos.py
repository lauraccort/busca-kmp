"""Experimentos: KMP x ingênuo, comparados SOMENTE pelo número de comparações.

Usa os repositórios do cadastro (cadastro.json) e as mesmas funções da
ferramenta. Rodar na pasta do projeto:

    python experimentos.py

Gera, na pasta resultados/:
    corpus.csv     URL, commit, arquivos pesquisados/ignorados e caracteres
    serie_N.csv    variação do tamanho do corpus
    serie_m.csv    variação do comprimento do padrão
    grafico_N.png  comparações em função de N
    grafico_m.png  comparações por caractere em função de m
"""

import csv
import os
import random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  

from busca import ler_cadastro  
from corpus import carregar_repositorio 
from kmp import kmp_search, prefix_function  
from naive import naive_search 

PASTA = "resultados"
SEMENTE = 2026                          
FRACOES = [0.25, 0.50, 0.75, 1.00]      
TAMANHOS_M = [1, 2, 4, 8, 16, 32, 64]   

PADROES_N = [
    "self",               
    "        return ",    
    "import os",          
    "zqxjkvbw",           
    " " * 16,            
]

FAMILIAS_M = {
    "linha real (def)":
        "def get_send_file_max_age(self, filename: str | None) -> int | None:",
    "espaços": " " * 64,
    "letras sem sentido": "zqxjkvbwpfmgylhd" * 4,
}


def categoria(z):
    if z == 0:
        return "ausente"
    if z <= 100:
        return "raro"
    return "frequente"


def medir(padrao, textos):
    """Roda os dois algoritmos sobre os MESMOS textos e confere as ocorrências."""
    # ingênuo
    occ_naive = set()
    busca_naive = 0
    for idx, texto in enumerate(textos):
        posicoes, c = naive_search(padrao, texto)
        busca_naive += c
        for p in posicoes:
            occ_naive.add((idx, p))

    pi, pre_kmp = prefix_function(padrao)
    occ_kmp = set()
    busca_kmp = 0
    for idx, texto in enumerate(textos):
        posicoes, c = kmp_search(padrao, texto, pi)
        busca_kmp += c
        for p in posicoes:
            occ_kmp.add((idx, p))

    if occ_naive != occ_kmp:
        raise AssertionError(f"ocorrências diferentes para {padrao!r}")

    return {"z": len(occ_kmp), "naive_busca": busca_naive,
            "kmp_pre": pre_kmp, "kmp_busca": busca_kmp}


def linha(serie, rotulo, padrao, textos, r):
    N = sum(len(t) for t in textos)
    total_naive = r["naive_busca"]
    total_kmp = r["kmp_pre"] + r["kmp_busca"]
    return {
        "serie": serie, "rotulo": rotulo, "padrao": repr(padrao), "m": len(padrao),
        "N": N, "arquivos": len(textos), "z": r["z"], "categoria": categoria(r["z"]),
        "naive_pre": 0, "naive_busca": r["naive_busca"],
        "kmp_pre": r["kmp_pre"], "kmp_busca": r["kmp_busca"],
        "naive_total": total_naive, "kmp_total": total_kmp,
        "razao_naive_kmp": round(total_naive / total_kmp, 3) if total_kmp else "",
        "mesmas_ocorrencias": True,
    }


def salvar_csv(nome, linhas):
    with open(os.path.join(PASTA, nome), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)


def main():
    os.makedirs(PASTA, exist_ok=True)

    todos = []
    linhas_corpus = []
    for repo in ler_cadastro():
        arquivos, ignorados = carregar_repositorio(repo["pasta"])
        chars = sum(len(t) for _, t in arquivos)
        linhas_corpus.append({"repositorio": repo["id"], "url": repo["url"],
                              "commit": repo["commit"], "arquivos": len(arquivos),
                              "ignorados": sum(ignorados.values()),
                              "detalhe_ignorados": str(ignorados), "caracteres": chars})
        for caminho, texto in arquivos:
            todos.append((repo["id"], caminho, texto))
        print(f"{repo['id']:15} {repo['commit'][:12]}  arquivos={len(arquivos)}"
              f"  ignorados={sum(ignorados.values())}  caracteres={chars}")
    salvar_csv("corpus.csv", linhas_corpus)
    todos.sort(key=lambda a: (a[0], a[1]))

    ordem = list(range(len(todos)))
    random.Random(SEMENTE).shuffle(ordem)
    linhas_N = []
    for f in FRACOES:
        escolhidos = sorted(ordem[: round(f * len(todos))])
        textos = [todos[i][2] for i in escolhidos]
        for padrao in PADROES_N:
            r = medir(padrao, textos)
            linhas_N.append(linha("N", f"{int(f * 100)}%", padrao, textos, r))
            print(f"[N {int(f * 100):3}%] {padrao!r:20} z={r['z']:6}"
                  f"  ingênuo={r['naive_busca']:9}  KMP={r['kmp_pre'] + r['kmp_busca']:9}")
    salvar_csv("serie_N.csv", linhas_N)

    textos = [t for _, _, t in todos]
    linhas_m = []
    for familia, base in FAMILIAS_M.items():
        for m in TAMANHOS_M:
            padrao = base[:m]
            r = medir(padrao, textos)
            linhas_m.append(linha("m", familia, padrao, textos, r))
            print(f"[m {familia[:12]:12}] m={m:2} z={r['z']:7}"
                  f"  ingênuo={r['naive_busca']:9}  KMP={r['kmp_pre'] + r['kmp_busca']:9}")
    salvar_csv("serie_m.csv", linhas_m)

    graficos(linhas_N, linhas_m)
    print("\nOK: os dois algoritmos produziram o mesmo conjunto de ocorrências em todas as configurações.")
    print(f"Resultados em {PASTA}/")


def graficos(linhas_N, linhas_m):
    cor = {"naive": "#f47230", "kmp": "#257de0"}

    fig, eixos = plt.subplots(1, len(PADROES_N), figsize=(18, 4), sharey=True)
    for ax, padrao in zip(eixos, PADROES_N):
        ls = [l for l in linhas_N if l["padrao"] == repr(padrao)]
        Ns = [l["N"] / 1e6 for l in ls]
        ax.plot(Ns, [l["naive_total"] / 1e6 for l in ls], "s-", color=cor["naive"], label="Ingênuo")
        ax.plot(Ns, [l["kmp_total"] / 1e6 for l in ls], "o--", color=cor["kmp"], label="KMP")
        ax.plot(Ns, Ns, ":", color="gray", label="N")
        ax.set_title(f"{padrao!r} (m={len(padrao)}, {ls[-1]['categoria']})", fontsize=9)
        ax.set_xlabel("N (milhões de caracteres)")
        ax.grid(alpha=0.3)
    eixos[0].set_ylabel("comparações (milhões)")
    eixos[0].legend()
    fig.suptitle("Comparações em função do tamanho do corpus N")
    fig.tight_layout()
    fig.savefig(os.path.join(PASTA, "grafico_N.png"), dpi=150)
    plt.close(fig)

    # comparações por caractere x m (um painel por família)
    fig, eixos = plt.subplots(1, len(FAMILIAS_M), figsize=(15, 4), sharey=True)
    for ax, familia in zip(eixos, FAMILIAS_M):
        ls = [l for l in linhas_m if l["rotulo"] == familia]
        ms = [l["m"] for l in ls]
        ax.plot(ms, [l["naive_total"] / l["N"] for l in ls], "s-", color=cor["naive"], label="Ingênuo")
        ax.plot(ms, [l["kmp_total"] / l["N"] for l in ls], "o--", color=cor["kmp"], label="KMP")
        ax.set_xscale("log", base=2)
        ax.set_xticks(ms, [str(m) for m in ms])
        ax.set_title(familia)
        ax.set_xlabel("m (comprimento do padrão)")
        ax.grid(alpha=0.3)
    eixos[0].set_ylabel("comparações / N")
    eixos[0].legend()
    fig.suptitle("Comparações por caractere em função de m (corpus completo)")
    fig.tight_layout()
    fig.savefig(os.path.join(PASTA, "grafico_m.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
