import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys

from corpus import carregar_repositorio
from kmp import prefix_function, kmp_search
from locate import localizar
from naive import naive_search

CADASTRO = "cadastro.json"
PASTA_REPOS = "repos"


# ---------------------------------------------------------------- cadastro
def ler_cadastro():
    if not os.path.exists(CADASTRO):
        return []
    with open(CADASTRO, encoding="utf-8") as f:
        return json.load(f)


def salvar_cadastro(repos):
    # grava num arquivo temporário e troca: se der erro no meio, o antigo fica intacto
    tmp = CADASTRO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(repos, f, indent=2, ensure_ascii=False)
    os.replace(tmp, CADASTRO)


def apagar_pasta(caminho):
    # no Windows, o git deixa arquivos somente-leitura; isto permite apagá-los
    def forcar(func, path, _):
        os.chmod(path, stat.S_IWRITE)
        func(path)
    shutil.rmtree(caminho, onerror=forcar)


def commit_atual(pasta):
    r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=pasta,
                       capture_output=True, text=True, check=True)
    return r.stdout.strip()


def comando_add(url):
    m = re.match(r"^https?://github\.com/([\w.-]+)/([\w.-]+?)(\.git)?/?$", url)
    if not m:
        print("Erro: URL inválida. Use https://github.com/<dono>/<nome>")
        return 1
    dono, nome = m.group(1), m.group(2)
    repo_id = f"{dono}/{nome}"

    repos = ler_cadastro()
    if any(r["id"].lower() == repo_id.lower() for r in repos):
        print(f"Erro: {repo_id} já está cadastrado.")
        return 1

    destino = os.path.join(PASTA_REPOS, f"{dono}__{nome}")
    if os.path.isdir(destino):
        print(f"Pasta {destino} já existe; reaproveitando a cópia local.")
    else:
        os.makedirs(PASTA_REPOS, exist_ok=True)
        print(f"Clonando {url} ...")
        r = subprocess.run(["git", "clone", "--depth", "1", url, destino],
                           capture_output=True, text=True)
        if r.returncode != 0:
            if os.path.exists(destino):
                apagar_pasta(destino)             # remove o clone incompleto
            print(f"Erro ao clonar: {r.stderr.strip()}")
            return 1                              # cadastro não foi alterado

    repos.append({"id": repo_id, "url": f"https://github.com/{dono}/{nome}",
                  "pasta": destino, "commit": commit_atual(destino)})
    salvar_cadastro(repos)
    print(f"Cadastrado: {repo_id}")
    return 0


def comando_list():
    repos = ler_cadastro()
    if not repos:
        print("Nenhum repositório cadastrado.")
    for r in repos:
        print(f"{r['id']}  {r['commit'][:12]}  {r['url']}")
    return 0


# ---------------------------------------------------------------- busca
def comando_search(padrao, algoritmo, quieto=False):
    if padrao == "":
        print("Erro: o padrão não pode ser vazio.")
        return 2
    if "\n" in padrao or "\r" in padrao:
        print("Erro: o padrão não pode conter quebras de linha.")
        return 2

    # pré-processamento: UMA vez por consulta, reutilizado em todos os arquivos
    if algoritmo == "kmp":
        pi, comp_pre = prefix_function(padrao)
        buscar = lambda texto: kmp_search(padrao, texto, pi)
    else:
        comp_pre = 0
        buscar = lambda texto: naive_search(padrao, texto)

    comp_busca = 0
    total_geral = 0
    pesquisados = 0
    ignorados_total = 0
    totais_repo = []

    for repo in ler_cadastro():
        arquivos, ignorados = carregar_repositorio(repo["pasta"])
        pesquisados += len(arquivos)
        ignorados_total += sum(ignorados.values())
        total_repo = 0

        for caminho, texto in arquivos:          # cada arquivo é independente
            posicoes, c = buscar(texto)
            comp_busca += c
            if posicoes:
                if not quieto:
                    for linha, coluna, conteudo in localizar(texto, posicoes):
                        print(f"{repo['id']}:{caminho}:{linha}:{coluna}: {conteudo}")
                    print(f"Total {caminho}: {len(posicoes)}")
                total_repo += len(posicoes)
        totais_repo.append((repo["id"], total_repo, ignorados))
        total_geral += total_repo

    print()
    for repo_id, total, _ in totais_repo:
        print(f"Total {repo_id}: {total}")              # inclusive quando é 0
    print(f"Total geral: {total_geral}")
    print()
    print(f"Arquivos pesquisados: {pesquisados}")
    print(f"Arquivos ignorados: {ignorados_total}")
    for repo_id, _, ignorados in totais_repo:
        if ignorados:
            print(f"  {repo_id}: {ignorados}")
    print(f"Comparações [{algoritmo}]: pré-processamento={comp_pre} "
          f"busca={comp_busca} total={comp_pre + comp_busca}")
    return 0


# ---------------------------------------------------------------- main
def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # acentos no Windows
    parser = argparse.ArgumentParser(prog="busca")
    sub = parser.add_subparsers(dest="comando", required=True)

    p_add = sub.add_parser("add", help="cadastra e clona um repositório")
    p_add.add_argument("url")

    sub.add_parser("list", help="lista os repositórios cadastrados")

    p_search = sub.add_parser("search", help="busca um padrão")
    p_search.add_argument("padrao")
    p_search.add_argument("--algorithm", choices=["kmp", "naive"], default="kmp")
    p_search.add_argument("--quiet", "-q", action="store_true",
                          help="mostra só os totais")

    args = parser.parse_args()
    if args.comando == "add":
        return comando_add(args.url)
    if args.comando == "list":
        return comando_list()
    return comando_search(args.padrao, args.algorithm, args.quiet)


if __name__ == "__main__":
    sys.exit(main())