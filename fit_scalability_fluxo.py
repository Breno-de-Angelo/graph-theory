"""Ajusta leis de potência aos resultados já coletados em results_fluxo/,
sem executar o benchmark novamente.

O benchmark usa a construção de pior caso para o algoritmo de Dinic: k
caminhos s-t disjuntos em vértices, de comprimentos 2, 3, ..., k+1. Essa
construção força exatamente k fases (uma por caminho, do mais curto ao mais
longo), com E = Theta(k^2) arcos, ou seja, k = Theta(sqrt(E)) fases -- o
comportamento de pior caso previsto pelo teorema de Even-Tarjan para redes de
capacidade unitária. Cada fase custa O(E), então o tempo total esperado é
O(E * sqrt(E)) = O(E^1.5). A memória (lista de adjacência residual) é sempre
O(V+E); como V = Theta(E) nesta construção, a memória também é O(E).
"""

import csv
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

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


def ler_csv(caminho):
    with open(os.path.join(DIRETORIO_RESULTADOS, caminho)) as arquivo:
        return list(csv.DictReader(arquivo))


def ajustar_constante(xs, ys, b):
    # Com o expoente b fixo (previsto pela teoria), ajusta apenas a
    # constante `a` por mínimos quadrados em escala log-log.
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = len(xs)
    log_a = sum(ly[i] - b * lx[i] for i in range(n)) / n
    a = math.exp(log_a)

    previsto_log = [log_a + b * x for x in lx]
    media_ly = sum(ly) / n
    ss_res = sum((ly[i] - previsto_log[i]) ** 2 for i in range(n))
    ss_tot = sum((y - media_ly) ** 2 for y in ly)
    r2 = 1 - ss_res / ss_tot

    return a, r2


def ajustar_livre(xs, ys):
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = len(xs)
    mx, my = sum(lx) / n, sum(ly) / n
    sxy = sum((lx[i] - mx) * (ly[i] - my) for i in range(n))
    sxx = sum((lx[i] - mx) ** 2 for i in range(n))
    b = sxy / sxx
    a = math.exp(my - b * mx)

    previsto = [my - b * mx + b * x for x in lx]
    ss_res = sum((ly[i] - previsto[i]) ** 2 for i in range(n))
    ss_tot = sum((y - my) ** 2 for y in ly)
    r2 = 1 - ss_res / ss_tot

    return a, b, r2


def gerar_grafico_com_ajuste(
    resultados, campo_x, rotulo_x, simbolo_x, campo_y, erro_y, rotulo_y, cor, caminho,
    expoente_teorico,
):
    xs = [int(r[campo_x]) for r in resultados]
    ys = [float(r[campo_y]) for r in resultados]
    erros = [float(r[erro_y]) for r in resultados]

    a, r2 = ajustar_constante(xs, ys, expoente_teorico)
    _, b_livre, r2_livre = ajustar_livre(xs, ys)

    fig, ax = plt.subplots()
    ax.errorbar(
        xs, ys, yerr=erros, fmt="o", color=cor, ecolor=cor,
        elinewidth=1, capsize=3, markersize=5, label="Medições",
    )

    x_continuo = [xs[0] * (xs[-1] / xs[0]) ** (i / 200) for i in range(201)]
    ajuste = [a * x**expoente_teorico for x in x_continuo]
    ax.plot(
        x_continuo, ajuste, "--", color="black", linewidth=1.3,
        label=rf"Ajuste: ${a:.2e} \cdot {simbolo_x}^{{{expoente_teorico}}}$ ($R^2$={r2:.4f})",
    )

    ax.set_xlabel(rotulo_x)
    ax.set_ylabel(rotulo_y)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.legend(fontsize=9, loc="upper left")

    fig.tight_layout()
    fig.savefig(os.path.join(DIRETORIO_RESULTADOS, caminho), dpi=300)
    plt.close(fig)

    print(
        f"{rotulo_y} vs {rotulo_x}: expoente teórico {expoente_teorico} -> R2={r2:.5f} "
        f"(expoente livre: {b_livre:.3f}, R2={r2_livre:.5f})"
    )


def main():
    resultados = ler_csv("scalability_fluxo_pior_caso.csv")

    # Tempo: k fases, cada uma O(E), com k = Theta(sqrt(E)) -> O(E^1.5)
    gerar_grafico_com_ajuste(
        resultados, "e", "Número de arcos (E)", "E", "tempo_media", "tempo_std",
        "Tempo (s)", "tab:blue", "scalability_fluxo_pior_caso_tempo_ajustado.png", 1.5,
    )
    # Memória: lista de adjacência residual, O(V+E) = O(E) nesta construção
    gerar_grafico_com_ajuste(
        resultados, "e", "Número de arcos (E)", "E", "memoria_media", "memoria_std",
        "Memória (MiB)", "tab:red", "scalability_fluxo_pior_caso_memoria_ajustado.png", 1,
    )


if __name__ == "__main__":
    main()
