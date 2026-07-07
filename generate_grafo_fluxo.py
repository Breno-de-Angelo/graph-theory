import argparse

from generate_graph import gerar_arcos


def formatar_grafo_fluxo(n, arcos, s, t, direcionado):
    linha_arcos = ", ".join(f"{origem} {destino}" for origem, destino in arcos)
    flag = "D" if direcionado else "U"
    return f"{n}\n{linha_arcos}\n{s} {t}\n{flag}\n"


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Gera um grafo aleatório com s, t e direção definidos, "
            "no formato aceito por questao14.py."
        )
    )
    parser.add_argument("nos", type=int, help="Número de nós do grafo")
    parser.add_argument("arcos", type=int, help="Número de arcos/arestas do grafo")
    parser.add_argument("-o", "--output", help="Arquivo de saída (padrão: stdout)")
    parser.add_argument("-s", "--seed", type=int, default=None, help="Semente aleatória")
    parser.add_argument(
        "--origem", type=int, default=0, help="Nó de origem s (padrão: 0)"
    )
    parser.add_argument(
        "--destino", type=int, default=None, help="Nó de destino t (padrão: N-1)"
    )
    parser.add_argument(
        "--nao-direcionado",
        action="store_true",
        help="Gera um grafo não direcionado (padrão: direcionado)",
    )
    args = parser.parse_args()

    destino = args.destino if args.destino is not None else args.nos - 1
    arcos = gerar_arcos(args.nos, args.arcos, seed=args.seed, permitir_laco=False)
    texto = formatar_grafo_fluxo(
        args.nos, arcos, args.origem, destino, not args.nao_direcionado
    )

    if args.output:
        with open(args.output, "w") as arquivo:
            arquivo.write(texto)
    else:
        print(texto, end="")


if __name__ == "__main__":
    main()
