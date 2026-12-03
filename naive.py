def naive_search(pattern, text):
    m = len(pattern)
    n = len(text)
    ocorrencias = []
    comparacoes = 0

    for s in range(n - m + 1):
        j = 0
        while j < m:                       
            comparacoes += 1               
            if text[s + j] != pattern[j]:
                break
            j += 1
        if j == m:                        
            ocorrencias.append(s)

    return ocorrencias, comparacoes


if __name__ == "__main__":
    print(naive_search("ABA", "ABABABA"))   # esperado: ([0, 2, 4], 11)
    print(naive_search("abcd", "abc"))      # esperado: ([], 0)