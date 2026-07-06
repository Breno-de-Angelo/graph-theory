# O grafo será representado por um número de elementos (N),
# uma lista de adjacência (A) e uma lista de adjacência reversa (AR)

# Recebendo dados
# Exemplo de Dados de Entrada:
# 5                 Número de nós
# 1 2, 3 4, 1 5     Arcos
N = int(input())

A = [list() for _ in range(N)]
AR = [list() for _ in range(N)]

for arco in input().split(','):
    arco_origem, arco_destino = map(int, arco.strip().split())
    A[arco_origem].append(arco_destino)
    AR[arco_destino].append(arco_origem)


# Funções úteis
def fecho_transitivo_direto(nos):
    # Retorna o conjunto de vizinhos partindo dos `nos`
    return {vizinho for no in nos for vizinho in A[no]}


def fecho_transitivo_inverso(nos):
    # Retorna o conjunto de vizinhos chegando aos `nos`
    return {vizinho for no in nos for vizinho in AR[no]}


componentes_fortemente_conexas = []
nos_visitados = set()

for no in range(N):
    if no in nos_visitados:
        continue

    atingiveis_direto = {no}
    while True:
        novos = fecho_transitivo_direto(atingiveis_direto) - atingiveis_direto
        if len(novos) == 0:
            # Sem mais vizinhos de ida
            break
        atingiveis_direto |= novos

    atingiveis_inverso = {no}
    while True:
        novos = fecho_transitivo_inverso(atingiveis_inverso) - atingiveis_inverso
        if len(novos) == 0:
            # Sem mais vizinhos de volta
            break
        atingiveis_inverso |= novos

    # A componente fortemente conexa é a interseção entre os atingíveis direto e inverso
    componente_fortemente_conexa = atingiveis_direto & atingiveis_inverso

    componentes_fortemente_conexas.append(componente_fortemente_conexa)
    nos_visitados |= componente_fortemente_conexa

print(componentes_fortemente_conexas)