import csv
import os
import statistics
import time
import tracemalloc

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import generate_graph as gg
import questao2 as q2

REPETICOES = 10
SEED_BASE = 42
DIRETORIO_RESULTADOS = "results"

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


def medir(n, e, seed):
    arcos = gg.gerar_arcos(n, e, seed=seed)

    # tracemalloc cobre a partir daqui para incluir TODAS as estruturas de dados
    # do algoritmo: as listas de adjacência A e AR (O(V+E)) e os conjuntos de
    # trabalho usados durante o cálculo das componentes (O(V)).
    tracemalloc.start()
    a, ar = gg.construir_adjacencias(n, arcos)
    t0 = time.perf_counter()
    q2.componentes_fortemente_conexas(n, a, ar)
    tempo = time.perf_counter() - t0
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return tempo, pico / (1024 * 1024)  # segundos, MiB


def medir_repetido(n, e, repeticoes=REPETICOES):
    tempos = []
    memorias = []

    for i in range(repeticoes):
        tempo, memoria = medir(n, e, seed=SEED_BASE + i)
        tempos.append(tempo)
        memorias.append(memoria)

    return {
        "n": n,
        "e": e,
        "tempo_media": statistics.mean(tempos),
        "tempo_std": statistics.stdev(tempos) if repeticoes > 1 else 0.0,
        "memoria_media": statistics.mean(memorias),
        "memoria_std": statistics.stdev(memorias) if repeticoes > 1 else 0.0,
    }


def salvar_csv(caminho, linhas):
    caminho = os.path.join(DIRETORIO_RESULTADOS, caminho)
    with open(caminho, "w", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0].keys()))
        escritor.writeheader()
        escritor.writerows(linhas)


def analise_por_nos():
    # Número de arcos escalado junto com o número de nós (grafo esparso, E = 2N)
    tamanhos = [50, 100, 250, 500, 1000, 2000, 4000, 8000]
    resultados = []

    for n in tamanhos:
        e = 2 * n
        resultado = medir_repetido(n, e)
        resultados.append(resultado)
        print(
            f"N={n:<6} E={e:<6} "
            f"tempo={resultado['tempo_media']:.4f}±{resultado['tempo_std']:.4f}s "
            f"memoria={resultado['memoria_media']:.3f}±{resultado['memoria_std']:.3f}MiB"
        )

    return resultados


def analise_por_arcos():
    # Número de nós fixo, variando a quantidade de arcos
    n = 1000
    quantidades_arcos = [500, 1000, 2000, 4000, 8000, 16000, 32000]
    resultados = []

    for e in quantidades_arcos:
        resultado = medir_repetido(n, e)
        resultados.append(resultado)
        print(
            f"N={n:<6} E={e:<6} "
            f"tempo={resultado['tempo_media']:.4f}±{resultado['tempo_std']:.4f}s "
            f"memoria={resultado['memoria_media']:.3f}±{resultado['memoria_std']:.3f}MiB"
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

    print(f"Análise variando o número de nós (E = 2N, {REPETICOES} repetições por ponto)")
    resultados_nos = analise_por_nos()
    salvar_csv("scalability_por_nos.csv", resultados_nos)
    gerar_grafico(
        resultados_nos, "n", "Número de nós (N)", "tempo_media", "tempo_std",
        "Tempo (s)", "tab:blue", "scalability_por_nos_tempo.png",
    )
    gerar_grafico(
        resultados_nos, "n", "Número de nós (N)", "memoria_media", "memoria_std",
        "Memória (MiB)", "tab:red", "scalability_por_nos_memoria.png",
    )

    print(f"\nAnálise variando o número de arcos (N = 1000, {REPETICOES} repetições por ponto)")
    resultados_arcos = analise_por_arcos()
    salvar_csv("scalability_por_arcos.csv", resultados_arcos)
    gerar_grafico(
        resultados_arcos, "e", "Número de arcos (E)", "tempo_media", "tempo_std",
        "Tempo (s)", "tab:blue", "scalability_por_arcos_tempo.png",
    )
    gerar_grafico(
        resultados_arcos, "e", "Número de arcos (E)", "memoria_media", "memoria_std",
        "Memória (MiB)", "tab:red", "scalability_por_arcos_memoria.png",
    )


if __name__ == "__main__":
    main()
