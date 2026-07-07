# O grafo será representado por um número de elementos (N),
# uma lista de adjacência (A) e uma lista de adjacência reversa (AR)

# Formato do arquivo/entrada:
# 5                 Número de nós
# 0 1, 2 3, 0 4     Arcos (linha vazia ou ausente se não houver arcos)

import argparse
import sys


def ler_grafo(linhas):
    n = int(linhas[0])

    a = [list() for _ in range(n)]
    ar = [list() for _ in range(n)]

    linha_arcos = linhas[1].strip() if len(linhas) > 1 else ""
    if linha_arcos:
        for arco in linha_arcos.split(','):
            arco_origem, arco_destino = map(int, arco.strip().split())
            a[arco_origem].append(arco_destino)
            ar[arco_destino].append(arco_origem)

    return n, a, ar


# Funções úteis
def fecho_transitivo_direto(a, fronteira):
    # Retorna o conjunto de vizinhos partindo da fronteira (nós descobertos na última iteração)
    return {vizinho for no in fronteira for vizinho in a[no]}


def fecho_transitivo_inverso(ar, fronteira):
    # Retorna o conjunto de vizinhos chegando à fronteira (nós descobertos na última iteração)
    return {vizinho for no in fronteira for vizinho in ar[no]}


def componentes_fortemente_conexas(n, a, ar):
    componentes = []
    nos_visitados = set()

    for no in range(n):
        if no in nos_visitados:
            continue

        # Cada iteração examina apenas os nós descobertos na fronteira anterior
        # (não o conjunto inteiro), como em uma busca em largura: cada nó e cada
        # arco são visitados no máximo uma vez por fecho, custando O(V+E).
        atingiveis_direto = {no}
        fronteira = {no}
        while fronteira:
            fronteira = fecho_transitivo_direto(a, fronteira) - atingiveis_direto
            atingiveis_direto |= fronteira

        atingiveis_inverso = {no}
        fronteira = {no}
        while fronteira:
            fronteira = fecho_transitivo_inverso(ar, fronteira) - atingiveis_inverso
            atingiveis_inverso |= fronteira

        # A componente fortemente conexa é a interseção entre os atingíveis direto e inverso
        componente_fortemente_conexa = atingiveis_direto & atingiveis_inverso

        componentes.append(componente_fortemente_conexa)
        nos_visitados |= componente_fortemente_conexa

    return componentes


def main():
    parser = argparse.ArgumentParser(
        description="Calcula as componentes fortemente conexas de um grafo."
    )
    parser.add_argument(
        "arquivo",
        nargs="?",
        help="Arquivo com a definição do grafo (padrão: lê do stdin)",
    )
    args = parser.parse_args()

    if args.arquivo:
        with open(args.arquivo) as arquivo:
            linhas = arquivo.readlines()
    else:
        linhas = sys.stdin.readlines()

    n, a, ar = ler_grafo(linhas)
    print(componentes_fortemente_conexas(n, a, ar))


if __name__ == "__main__":
    main()
