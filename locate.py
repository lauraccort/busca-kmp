def localizar(texto, posicoes):
    """Converte posições (crescentes) em (linha, coluna, conteúdo da linha)."""
    resultado = []
    n = len(texto)
    pos = 0            
    linha = 1
    inicio_linha = 0

    for p in posicoes:
        while pos < p:
            if texto[pos] == "\n":
                linha += 1
                inicio_linha = pos + 1
            pos += 1

        fim = p
        while fim < n and texto[fim] != "\n":
            fim += 1
        conteudo = texto[inicio_linha:fim]
        if conteudo.endswith("\r"):          
            conteudo = conteudo[:-1]

        coluna = p - inicio_linha + 1
        resultado.append((linha, coluna, conteudo))
    return resultado


if __name__ == "__main__":
    print(localizar("ABABABA\nfim", [0, 2, 4]))

    print(localizar("olá\nConfiguração: ação", [12, 18]))

    print(localizar("abc\r\nxx abc", [0, 8]))