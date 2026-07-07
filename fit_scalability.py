"""Ajusta T(N) = a*N^b aos resultados já coletados em
results/scalability_por_nos.csv, sem executar o benchmark novamente.

O expoente b é fixado no valor previsto pela análise teórica de
complexidade (O(N^2) para tempo, O(N^1) para memória) e apenas a
constante a é ajustada por mínimos quadrados. Isso testa diretamente
se o modelo teórico explica os dados, em vez de ajustar um expoente
livre que poderia mascarar divergências do modelo."""

import csv
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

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


def ler_csv(caminho):
    with open(os.path.join(DIRETORIO_RESULTADOS, caminho)) as arquivo:
        return list(csv.DictReader(arquivo))


def ajustar_constante(xs, ys, b):
    # Com b fixo, resta ajustar apenas a constante `a` por mínimos quadrados
    # em escala log-log: log(a) = média(log(y_i) - b*log(x_i)). Trabalhar em
    # log-espaço (em vez de espaço linear) é o que corresponde ao gráfico
    # log-log e evita que os pontos de maior N (com valores absolutos muito
    # maiores) dominem sozinhos o erro quadrático, mascarando desvios nos
    # pontos de N pequeno.
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    log_a = sum(ly[i] - b * lx[i] for i in range(len(xs))) / len(xs)
    a = math.exp(log_a)

    previsto_log = [log_a + b * x for x in lx]
    media_ly = sum(ly) / len(ly)
    ss_res = sum((ly[i] - previsto_log[i]) ** 2 for i in range(len(ly)))
    ss_tot = sum((y - media_ly) ** 2 for y in ly)
    r2 = 1 - ss_res / ss_tot

    return a, r2


def gerar_grafico_com_ajuste(
    resultados, campo_y, erro_y, rotulo_y, cor, caminho, expoente_teorico
):
    ns = [int(r["n"]) for r in resultados]
    ys = [float(r[campo_y]) for r in resultados]
    erros = [float(r[erro_y]) for r in resultados]

    a, r2 = ajustar_constante(ns, ys, expoente_teorico)

    fig, ax = plt.subplots()
    ax.errorbar(
        ns, ys, yerr=erros, fmt="o", color=cor, ecolor=cor,
        elinewidth=1, capsize=3, markersize=5, label="Medições",
    )

    n_continuo = [ns[0] * (ns[-1] / ns[0]) ** (i / 200) for i in range(201)]
    ajuste = [a * n**expoente_teorico for n in n_continuo]
    ax.plot(
        n_continuo, ajuste, "--", color="black", linewidth=1.3,
        label=rf"Ajuste: ${a:.2e} \cdot N^{expoente_teorico}$ ($R^2$={r2:.4f})",
    )

    ax.set_xlabel("Número de nós (N)")
    ax.set_ylabel(rotulo_y)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.legend(fontsize=9, loc="upper left")

    fig.tight_layout()
    fig.savefig(os.path.join(DIRETORIO_RESULTADOS, caminho), dpi=300)
    plt.close(fig)

    print(f"{rotulo_y}: ajuste com N^{expoente_teorico} fixo -> R2={r2:.5f}")


def main():
    resultados = ler_csv("scalability_por_nos.csv")

    # Teórico: tempo O(V*E) = O(N^2) pois E = 2N; memória O(V+E) = O(N)
    # (ver justificativa detalhada na análise textual).
    gerar_grafico_com_ajuste(
        resultados, "tempo_media", "tempo_std", "Tempo (s)",
        "tab:blue", "scalability_por_nos_tempo_ajustado.png", 2,
    )
    gerar_grafico_com_ajuste(
        resultados, "memoria_media", "memoria_std", "Memória (MiB)",
        "tab:red", "scalability_por_nos_memoria_ajustado.png", 1,
    )


if __name__ == "__main__":
    main()
