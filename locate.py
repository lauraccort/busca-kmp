def localizar(texto, posicoes):
    """Converte posições (crescentes) em (linha, coluna, conteúdo da linha)."""
    resultado = []
    n = len(texto)
    pos = 0            # até onde já examinamos o texto
    linha = 1
    inicio_linha = 0

    for p in posicoes:
        # avança até a ocorrência, contando quebras de linha
        while pos < p:
            if texto[pos] == "\n":
                linha += 1
                inicio_linha = pos + 1
            pos += 1

        # acha o fim da linha, para mostrar o conteúdo
        fim = p
        while fim < n and texto[fim] != "\n":
            fim += 1
        conteudo = texto[inicio_linha:fim]
        if conteudo.endswith("\r"):          # arquivos do Windows (CRLF)
            conteudo = conteudo[:-1]

        coluna = p - inicio_linha + 1
        resultado.append((linha, coluna, conteudo))
    return resultado


if __name__ == "__main__":
    print(localizar("ABABABA\nfim", [0, 2, 4]))
    # esperado: [(1, 1, 'ABABABA'), (1, 3, 'ABABABA'), (1, 5, 'ABABABA')]

    print(localizar("olá\nConfiguração: ação", [12, 18]))
    # esperado: [(2, 9, 'Configuração: ação'), (2, 15, 'Configuração: ação')]

    print(localizar("abc\r\nxx abc", [0, 8]))
    # esperado: [(1, 1, 'abc'), (2, 4, 'xx abc')]