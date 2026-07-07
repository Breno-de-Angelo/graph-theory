import csv
import os
import statistics
import time
import tracemalloc

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import questao14 as q14

REPETICOES = 5
DIRETORIO_RESULTADOS = "results_fluxo"

plt.rcParams.update(
    {
        "font.size": 11,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.figsize": (5.5, 4),
    }
)


def gerar_grafo_pior_caso(k):
    # Construção clássica que força exatamente k fases no algoritmo de Dinic:
    # k caminhos s-t disjuntos em vértices (exceto por s e t), de comprimentos
    # 2, 3, ..., k+1. Como os caminhos têm comprimentos distintos, o grafo de
    # níveis de cada fase contém só o caminho ainda não saturado de menor
    # comprimento (os arcos dos caminhos mais longos que levam a t nunca
    # satisfazem nivel[v] = nivel[u] + 1, pois o nível de t é fixado pelo
    # caminho mais curto disponível). Cada fase satura exatamente 1 caminho,
    # então são necessárias k fases para achar o fluxo máximo (= k).
    #
    # Número de arcos: E = sum_{L=2}^{k+1} L = (k+1)(k+2)/2 - 1 = Theta(k^2),
    # logo k = Theta(sqrt(E)) -- o número de fases é exatamente o previsto
    # pelo teorema de Even-Tarjan, tornando este o caso de teste que de fato
    # exercita o limite O(E*sqrt(E)), ao contrário de grafos aleatórios (que
    # nunca fogem de poucas fases, ver discussão no relatório).
    arcos = []
    proximo_no = 2  # 0 = s, 1 = t

    for comprimento in range(2, k + 2):
        anterior = 0
        for _ in range(comprimento - 1):
            atual = proximo_no
            proximo_no += 1
            arcos.append((anterior, atual))
            anterior = atual
        arcos.append((anterior, 1))

    n = proximo_no
    return n, arcos


def medir(k):
    n, arcos = gerar_grafo_pior_caso(k)

    # tracemalloc cobre a partir daqui para incluir todas as estruturas de
    # dados do algoritmo: a lista de adjacência residual (O(V+E)) e as
    # estruturas de trabalho da BFS/DFS (O(V)) em cada fase do Dinic.
    tracemalloc.start()
    grafo = q14.construir_grafo(n, arcos, direcionado=True)
    t0 = time.perf_counter()
    fluxo = q14.maximo_caminhos_disjuntos_em_arestas(grafo, 0, 1)
    tempo = time.perf_counter() - t0
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return tempo, pico / (1024 * 1024), fluxo, n, len(arcos)  # segundos, MiB


def medir_repetido(k, repeticoes=REPETICOES):
    tempos = []
    memorias = []

    for _ in range(repeticoes):
        tempo, memoria, fluxo, n, e = medir(k)
        tempos.append(tempo)
        memorias.append(memoria)

    return {
        "k": k,
        "n": n,
        "e": e,
        "tempo_media": statistics.mean(tempos),
        "tempo_std": statistics.stdev(tempos) if repeticoes > 1 else 0.0,
        "memoria_media": statistics.mean(memorias),
        "memoria_std": statistics.stdev(memorias) if repeticoes > 1 else 0.0,
        "fluxo": fluxo,
    }


def salvar_csv(caminho, linhas):
    caminho = os.path.join(DIRETORIO_RESULTADOS, caminho)
    with open(caminho, "w", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0].keys()))
        escritor.writeheader()
        escritor.writerows(linhas)


def analise_pior_caso():
    valores_k = [10, 20, 40, 70, 100, 150, 200, 250, 300]
    resultados = []

    for k in valores_k:
        resultado = medir_repetido(k)
        resultados.append(resultado)
        print(
            f"k={k:<6} E={resultado['e']:<8} "
            f"tempo={resultado['tempo_media']:.4f}±{resultado['tempo_std']:.4f}s "
            f"memoria={resultado['memoria_media']:.3f}±{resultado['memoria_std']:.3f}MiB "
            f"fluxo={resultado['fluxo']}"
        )

    return resultados


def gerar_grafico(resultados, campo_x, rotulo_x, campo_y, erro_y, rotulo_y, cor, caminho):
    eixo_x = [linha[campo_x] for linha in resultados]
    eixo_y = [linha[campo_y] for linha in resultados]
    erro = [linha[erro_y] for linha in resultados]

    fig, ax = plt.subplots()
    ax.errorbar(
        eixo_x,
        eixo_y,
        yerr=erro,
        fmt="o-",
        color=cor,
        ecolor=cor,
        elinewidth=1,
        capsize=3,
        markersize=5,
        linewidth=1.5,
    )
    ax.set_xlabel(rotulo_x)
    ax.set_ylabel(rotulo_y)
    ax.set_xscale("log")
    ax.set_yscale("log")

    fig.tight_layout()
    fig.savefig(os.path.join(DIRETORIO_RESULTADOS, caminho), dpi=300)
    plt.close(fig)


def main():
    os.makedirs(DIRETORIO_RESULTADOS, exist_ok=True)

    print(
        f"Análise no caso de pior caso (k caminhos disjuntos de comprimentos "
        f"2..k+1, E = Theta(k^2), {REPETICOES} repetições por ponto)"
    )
    resultados = analise_pior_caso()
    salvar_csv("scalability_fluxo_pior_caso.csv", resultados)
    gerar_grafico(
        resultados, "e", "Número de arcos (E)", "tempo_media", "tempo_std",
        "Tempo (s)", "tab:blue", "scalability_fluxo_pior_caso_tempo.png",
    )
    gerar_grafico(
        resultados, "e", "Número de arcos (E)", "memoria_media", "memoria_std",
        "Memória (MiB)", "tab:red", "scalability_fluxo_pior_caso_memoria.png",
    )


if __name__ == "__main__":
    main()
