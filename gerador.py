import random
import sys

def gerar_instancia(n, m, seed=None):
    if seed is not None:
        random.seed(seed)

    max_jogos = n * (n - 1)
    if m > max_jogos:
        raise ValueError("m demasiado grande")

    todos_jogos = [(i, j) for i in range(1, n + 1)
                          for j in range(1, n + 1) if i != j]

    jogos_realizados = random.sample(todos_jogos, m)

    print(n, m)
    for i, j in jogos_realizados:
        r = random.choice([0, i, j])
        print(i, j, r)

if __name__ == "__main__":
    n = int(sys.argv[1])
    m = int(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else None
    gerar_instancia(n, m, seed)
