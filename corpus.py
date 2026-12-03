import os
import stat
import subprocess


def listar_arquivos(repo_dir):
    """Lista os arquivos versionados do repositório (git ls-files)."""
    resultado = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=repo_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    caminhos = []
    for bruto in resultado.stdout.split(b"\x00"):   # -z separa os nomes por \0
        if bruto:
            caminhos.append(os.fsdecode(bruto))
    return caminhos


def ler_texto(caminho):
    """Devolve (texto, None) se der para ler, ou (None, motivo) se for ignorado."""
    try:
        info = os.lstat(caminho)          # lstat NÃO segue links simbólicos
    except OSError:
        return None, "erro de leitura"
    if not stat.S_ISREG(info.st_mode):
        return None, "não regular (link simbólico)"

    try:
        with open(caminho, "rb") as f:    # lê os BYTES, sem decodificar ainda
            dados = f.read()
    except OSError:
        return None, "erro de leitura"

    if b"\x00" in dados:
        return None, "binário"
    try:
        texto = dados.decode("utf-8")
    except UnicodeDecodeError:
        return None, "não UTF-8"
    if texto.startswith("\ufeff"):        # remove o BOM, se houver
        texto = texto[1:]
    return texto, None


def carregar_repositorio(repo_dir):
    """Devolve (lista de (caminho, texto), dicionário de ignorados por motivo)."""
    arquivos = []
    ignorados = {}
    for rel in listar_arquivos(repo_dir):
        texto, motivo = ler_texto(os.path.join(repo_dir, rel))
        if texto is None:
            ignorados[motivo] = ignorados.get(motivo, 0) + 1
        else:
            arquivos.append((rel, texto))
    return arquivos, ignorados


if __name__ == "__main__":
    arquivos, ignorados = carregar_repositorio("repos/psf__requests")
    total_chars = sum(len(t) for _, t in arquivos)
    print("Arquivos lidos:", len(arquivos))
    print("Ignorados:", ignorados)
    print("Caracteres:", total_chars)
    print("Exemplos:", [c for c, _ in arquivos[:5]])