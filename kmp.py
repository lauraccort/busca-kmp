from naive import naive_search

def prefix_function(pattern):
    m = len(pattern)
    pi = [0] * m
    k = 0
    comparacoes = 0
    for q in range(1, m):
        while True:
            comparacoes += 1
            if pattern[k] == pattern[q]:
                k += 1
                break
            if k == 0:
                break
            k = pi[k - 1]
        pi[q] = k
    return pi, comparacoes


def kmp_search(pattern, text, pi):
    m = len(pattern)
    n = len(text)
    ocorrencias = []
    comparacoes = 0
    if m > n:
        return ocorrencias, comparacoes

    k = 0
    for i in range(n):
        while True:
            comparacoes += 1
            if pattern[k] == text[i]:
                k += 1
                break
            if k == 0:
                break
            k = pi[k - 1]
        if k == m:
            ocorrencias.append(i - m + 1)
            k = pi[m - 1]
    return ocorrencias, comparacoes


if __name__ == "__main__":
    # 1) Contagem exata num exemplo pequeno
    pi, pre = prefix_function("ABA")
    occ, busca = kmp_search("ABA", "ABABABA", pi)
    print("KMP     :", occ, "pré =", pre, "busca =", busca)        # pré = 2, busca = 7
    print("Ingênuo :", naive_search("ABA", "ABABABA"))              # ([0, 2, 4], 11)

    # 2) Pior caso do ingênuo: texto "aaaa...a", padrão "aaaaaaaaab"
    n, m = 200, 10
    texto = "a" * n
    padrao = "a" * (m - 1) + "b"
    _, c_naive = naive_search(padrao, texto)
    pi, pre = prefix_function(padrao)
    _, busca = kmp_search(padrao, texto, pi)
    print(f"Pior caso: ingênuo = {c_naive}  (teoria: (n-m+1)*m = {(n - m + 1) * m})")
    print(f"           KMP     = {pre} + {busca}  (limites: 2(m-1) = {2 * (m - 1)}, 2n = {2 * n})")

    # 3) Os dois algoritmos continuam achando as mesmas ocorrências
    testes = [("ABA", "ABABABA"), ("aa", "aaaaa"), ("AABAAA", "AABAABAAAA"),
              ("ação", "Configuração: ação"), ("xyz", "")]
    for padrao, texto in testes:
        pi, _ = prefix_function(padrao)
        r_kmp, _ = kmp_search(padrao, texto, pi)
        r_naive, _ = naive_search(padrao, texto)
        print(f"{padrao!r:10} {'OK' if r_kmp == r_naive else 'DIFERENTE!'}")