import pulp
import sys

def solve():
    # Leitura robusta
    input_data = sys.stdin.read().split()
    if not input_data: return
    it = iter(input_data)
    try:
        n = int(next(it))
        m = int(next(it))
    except: return

    pts_atuais = [0] * (n + 1)
    jogos_feitos = set()
    for _ in range(m):
        u, v, r = int(next(it)), int(next(it)), int(next(it))
        jogos_feitos.add((u, v))
        if r == 0:
            pts_atuais[u] += 1
            pts_atuais[v] += 1
        else:
            pts_atuais[r] += 3

    # Jogos em falta
    faltam = []
    por_equipa = [[] for _ in range(n + 1)]
    for u in range(1, n + 1):
        for v in range(1, n + 1):
            if u != v and (u, v) not in jogos_feitos:
                idx = len(faltam)
                faltam.append((u, v))
                por_equipa[u].append(idx)
                por_equipa[v].append(idx)

    resultados = []
    for i in range(1, n + 1):
        idx_i = [idx for idx in por_equipa[i]]
        set_idx_i = set(idx_i)
        
        # Se i ganhar tudo, chega ao topo? (Early exit)
        if any(pts_atuais[j] > pts_atuais[i] + 3 * len(idx_i) for j in range(1, n + 1) if j != i):
            resultados.append("-1")
            continue

        prob = pulp.LpProblem(f"MinWin{i}", pulp.LpMinimize)
        
        # Variáveis para TODOS os jogos que faltam
        # Para cada jogo k entre (u, v):
        # win_u[k]=1 (u ganha), win_v[k]=1 (v ganha), ambos 0 (empate)
        win_u = {}
        win_v = {}
        for k, (u, v) in enumerate(faltam):
            wu = pulp.LpVariable(f"wu_{k}", cat=pulp.LpBinary)
            wv = pulp.LpVariable(f"wv_{k}", cat=pulp.LpBinary)
            prob += wu + wv <= 1
            win_u[k] = wu
            win_v[k] = wv

        # Objetivo: Minimizar vitórias da equipa i
        vitorias_i = []
        for k in idx_i:
            u, v = faltam[k]
            vitorias_i.append(win_u[k] if u == i else win_v[k])
        prob += pulp.lpSum(vitorias_i)

        # Pontuação final de cada equipa
        def get_pts_expr(equipa):
            expr = [pts_atuais[equipa]]
            for k in por_equipa[equipa]:
                u, v = faltam[k]
                wu, wv = win_u[k], win_v[k]
                if equipa == u:
                    # Pontos = 3*vitoria + 1*empate = 3*wu + 1*(1-wu-wv) = 2*wu - wv + 1
                    expr.append(2 * wu - wv + 1)
                else:
                    expr.append(2 * wv - wu + 1)
            return pulp.lpSum(expr)

        p_final_i = get_pts_expr(i)

        # Restrição: Ninguém ultrapassa i (critério favorável: p_j <= p_i)
        for j in range(1, n + 1):
            if j == i: continue
            prob += get_pts_expr(j) <= p_final_i

        # Resolver
        status = prob.solve(pulp.PULP_CBC_CMD(msg=0))
        
        if status == pulp.LpStatusOptimal:
            # Garantir que o valor é arredondado corretamente
            res = int(pulp.value(pulp.lpSum(vitorias_i)) + 0.5)
            resultados.append(str(res))
        else:
            resultados.append("-1")

    sys.stdout.write("\n".join(resultados) + "\n")

if __name__ == "__main__":
    solve()