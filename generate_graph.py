import argparse
import random


def gerar_arcos(n, e, seed=None, permitir_laco=True):
    rng = random.Random(seed)
    arcos = []

    for _ in range(e):
        origem = rng.randrange(n)
        destino = rng.randrange(n)
        if not permitir_laco:
            while destino == origem:
                destino = rng.randrange(n)
        arcos.append((origem, destino))

    return arcos


def construir_adjacencias(n, arcos):
    a = [list() for _ in range(n)]
    ar = [list() for _ in range(n)]

    for origem, destino in arcos:
        a[origem].append(destino)
        ar[destino].append(origem)

    return a, ar


def formatar_grafo(n, arcos):
    linha_arcos = ", ".join(f"{origem} {destino}" for origem, destino in arcos)
    return f"{n}\n{linha_arcos}\n"


def main():
    parser = argparse.ArgumentParser(
        description="Gera um grafo direcionado aleatório no formato aceito por questao2.py."
    )
    parser.add_argument("nos", type=int, help="Número de nós do grafo")
    parser.add_argument("arcos", type=int, help="Número de arcos do grafo")
    parser.add_argument("-o", "--output", help="Arquivo de saída (padrão: stdout)")
    parser.add_argument("-s", "--seed", type=int, default=None, help="Semente aleatória")
    parser.add_argument(
        "--sem-laco",
        action="store_true",
        help="Não gera arcos que saem e chegam no mesmo nó",
    )
    args = parser.parse_args()

    arcos = gerar_arcos(args.nos, args.arcos, seed=args.seed, permitir_laco=not args.sem_laco)
    texto = formatar_grafo(args.nos, arcos)

    if args.output:
        with open(args.output, "w") as arquivo:
            arquivo.write(texto)
    else:
        print(texto, end="")


if __name__ == "__main__":
    main()
