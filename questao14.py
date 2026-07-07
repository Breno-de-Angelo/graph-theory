# Dado um grafo G = (V, E) (direcionado ou não direcionado) e dois vértices
# distintos s, t, determina o número máximo de caminhos entre s e t que são
# dois a dois disjuntos em arestas.
#
# Pelo teorema de Menger, esse número é igual ao fluxo máximo de s para t
# quando cada aresta tem capacidade 1. Calculamos esse fluxo máximo com o
# algoritmo de Dinic: a cada fase, uma BFS particiona os nós em níveis
# (grafo de níveis) e uma DFS encontra um fluxo bloqueador nesse grafo de
# níveis, usando um ponteiro por nó (`proxima_aresta`) para nunca reexaminar
# uma aresta já esgotada na mesma fase.
#
# Como todas as arestas têm capacidade 1, cada aresta participa de no
# máximo um caminho aumentante por fase (uma vez usada, sua capacidade
# residual cai a 0), então o custo de uma fase é O(E). O teorema de
# Even-Tarjan garante ainda que, em redes de capacidade unitária, o número
# de fases é O(sqrt(E)). Isso dá complexidade total O(E * sqrt(E)),
# estritamente melhor que o limite geral O(V*E^2) de Edmonds-Karp.
#
# Formato do arquivo/entrada:
# 5                 Número de nós
# 0 1, 1 2, 0 2     Arcos/arestas (linha vazia se não houver)
# 0 2               s e t
# D                 D = direcionado, U = não direcionado

import argparse
import sys
from collections import deque


def adicionar_aresta(grafo, u, v):
    # Cada aresta é armazenada como [destino, capacidade_residual, indice_da_reversa].
    # Como toda aresta tem capacidade 1, a residual é sempre 0 ou 1.
    grafo[u].append([v, 1, len(grafo[v])])
    grafo[v].append([u, 0, len(grafo[u]) - 1])


def construir_grafo(n, arcos, direcionado):
    # Arestas não direcionadas viram um par de arcos antiparalelos, cada um
    # com capacidade 1 (técnica padrão para reduzir fluxo em grafos não
    # direcionados a fluxo em grafos direcionados).
    grafo = [[] for _ in range(n)]

    for u, v in arcos:
        adicionar_aresta(grafo, u, v)
        if not direcionado:
            adicionar_aresta(grafo, v, u)

    return grafo


def ler_entrada(linhas):
    n = int(linhas[0])

    linha_arcos = linhas[1].strip() if len(linhas) > 1 else ""
    arcos = []
    if linha_arcos:
        for arco in linha_arcos.split(','):
            u, v = map(int, arco.strip().split())
            arcos.append((u, v))

    s, t = map(int, linhas[2].split())
    direcionado = linhas[3].strip().upper() == "D"

    grafo = construir_grafo(n, arcos, direcionado)

    return grafo, s, t


def bfs_niveis(grafo, s, t):
    # Particiona os nós alcançáveis em níveis (distância em arcos residuais
    # a partir de s). O grafo de níveis só contém arcos u->v com
    # nivel[v] = nivel[u] + 1, o que garante que toda DFS no fluxo
    # bloqueador segue apenas caminhos mínimos.
    nivel = [-1] * len(grafo)
    nivel[s] = 0
    fila = deque([s])

    while fila:
        u = fila.popleft()
        for v, capacidade, _ in grafo[u]:
            if capacidade > 0 and nivel[v] == -1:
                nivel[v] = nivel[u] + 1
                fila.append(v)

    return nivel if nivel[t] != -1 else None


def construir_grafo_nivel(grafo, nivel):
    # Materializa o grafo de níveis: para cada nó, mantém só as arestas
    # u->v com nivel[v] = nivel[u] + 1. As arestas são as mesmas listas
    # (por referência) do grafo original, então atualizações de capacidade
    # feitas durante o fluxo bloqueador já ficam refletidas aqui.
    grafo_nivel = [[] for _ in range(len(grafo))]

    for u, nivel_u in enumerate(nivel):
        if nivel_u == -1:
            continue
        for aresta in grafo[u]:
            if nivel[aresta[0]] == nivel_u + 1:
                grafo_nivel[u].append(aresta)

    return grafo_nivel


def fluxo_bloqueador(grafo, grafo_nivel, s, t):
    # Encontra um fluxo bloqueador percorrendo só o grafo de níveis: satura
    # repetidamente caminhos s-t, com `proxima_aresta[u]` lembrando, de uma
    # fase para a outra, qual aresta de u ainda não foi descartada — nenhuma
    # aresta é reexaminada depois de esgotada ou identificada como sem saída.
    n = len(grafo)
    proxima_aresta = [0] * n
    fluxo_total = 0

    while True:
        caminho = [s]
        arestas_usadas = []

        while caminho[-1] != t:
            u = caminho[-1]
            avancou = False

            while proxima_aresta[u] < len(grafo_nivel[u]):
                aresta = grafo_nivel[u][proxima_aresta[u]]
                if aresta[1] > 0:
                    caminho.append(aresta[0])
                    arestas_usadas.append(aresta)
                    avancou = True
                    break
                proxima_aresta[u] += 1

            if not avancou:
                if len(caminho) == 1:
                    return fluxo_total
                caminho.pop()
                arestas_usadas.pop()
                proxima_aresta[caminho[-1]] += 1

        # Capacidade unitária: todo caminho encontrado satura em exatamente 1
        # unidade de fluxo, então não é preciso calcular um gargalo.
        for aresta in arestas_usadas:
            v, _, indice_reversa = aresta
            aresta[1] = 0
            grafo[v][indice_reversa][1] = 1

        fluxo_total += 1


def maximo_caminhos_disjuntos_em_arestas(grafo, s, t):
    fluxo_total = 0

    while True:
        nivel = bfs_niveis(grafo, s, t)
        if nivel is None:
            break
        grafo_nivel = construir_grafo_nivel(grafo, nivel)
        fluxo_total += fluxo_bloqueador(grafo, grafo_nivel, s, t)

    return fluxo_total


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Calcula o número máximo de caminhos entre s e t que são "
            "dois a dois disjuntos em arestas."
        )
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

    grafo, s, t = ler_entrada(linhas)
    print(maximo_caminhos_disjuntos_em_arestas(grafo, s, t))


if __name__ == "__main__":
    main()
