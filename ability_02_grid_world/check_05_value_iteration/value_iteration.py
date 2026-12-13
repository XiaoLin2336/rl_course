"""能力点2 核验5：在核验4的 5x5 网格上实现值迭代，并从所有可达非终点格执行策略。

运行：.venv/Scripts/python.exe ability_02_grid_world/check_05_value_iteration/value_iteration.py

地图与环境直接复用核验4（check_04_grid_env/map.json 与 grid_world.py），
保证第 5 项与第 4 项是同一网格。值迭代在从环境推导出的确定性 MDP 模型上进行；
策略验证则调用真实环境 GridWorld.step 逐起点执行，不是公式推导。

生成：
  csv_test/iteration_log.csv   每轮迭代的 delta（迭代停止记录）
  csv_test/value_table.csv     状态值表
  csv_test/action_table.csv    动作表（贪心策略）
  csv_test/policy_rollout.csv  逐起点、逐回合执行路径
  csv_test/start_summary.csv   每个起点的到达结果
  test_summary.txt             汇总
"""

from __future__ import annotations

import csv
import json
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECK04 = HERE.parent / "check_04_grid_env"
sys.path.insert(0, str(CHECK04))
from grid_world import ACTIONS, GridWorld  # noqa: E402

MAP_PATH = CHECK04 / "map.json"
CSV_DIR = HERE / "csv_test"
GAMMA = 0.9
THETA = 1e-9
MAX_ITER = 2000
MAX_STEPS = 50


def load_cfg():
    return json.loads(MAP_PATH.read_text(encoding="utf-8"))


def model_step(state, action, cfg):
    """从核验4环境推导的确定性一步转移，返回 (next, reward, terminated, blocked, reason)。

    规则与 grid_world.step 完全一致：越界或进禁区 -> 位置不变、reward=-2；
    到达终点 -> reward=+1、terminated；其余每步 -1。
    """
    rows, cols = cfg["rows"], cfg["cols"]
    forbidden = set(cfg["forbidden"])
    goal = cfg["goal"]
    row, col = GridWorld.to_rc(state)
    _name, dr, dc = ACTIONS[action]
    nr, nc = row + dr, col + dc

    if not (1 <= nr <= rows and 1 <= nc <= cols):
        return state, -2, False, True, "out_of_boundary"
    nxt = GridWorld.to_n(nr, nc)
    if nxt in forbidden:
        return state, -2, False, True, "forbidden_cell"
    if nxt == goal:
        return nxt, 1, True, False, "reached_goal"
    return nxt, -1, False, False, ""


def reachable_states(cfg):
    """从起点 BFS 得到所有可达状态（含终点）。"""
    start = cfg["start"]
    seen = {start}
    queue = deque([start])
    while queue:
        s = queue.popleft()
        for a in ACTIONS:
            nxt, _r, _t, blocked, _reason = model_step(s, a, cfg)
            if blocked or nxt in seen:
                continue
            seen.add(nxt)
            queue.append(nxt)
    return seen


def save_csv(name, fields, rows):
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    with (CSV_DIR / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    cfg = load_cfg()
    goal, forbidden = cfg["goal"], set(cfg["forbidden"])
    states = [n for n in range(1, cfg["rows"] * cfg["cols"] + 1) if n not in forbidden]

    # ---------- 值迭代 ----------
    V = {s: 0.0 for s in states}
    iter_rows = []
    delta = float("inf")
    used_iter = 0
    for k in range(1, MAX_ITER + 1):
        used_iter = k
        delta = 0.0
        for s in states:
            if s == goal:
                continue
            best = -float("inf")
            for a in ACTIONS:
                nxt, r, term, _blocked, _reason = model_step(s, a, cfg)
                q = r + (0.0 if term else GAMMA * V[nxt])
                if q > best:
                    best = q
            delta = max(delta, abs(best - V[s]))
            V[s] = best
        iter_rows.append({"iter": k, "delta": f"{delta:.12f}"})
        if delta < THETA:
            break
    converged = delta < THETA

    # ---------- 动作表（贪心策略，平局取编号小的动作）----------
    policy = {}
    action_rows = []
    for s in states:
        if s == goal:
            continue
        qs = []
        for a in ACTIONS:
            nxt, r, term, blocked, reason = model_step(s, a, cfg)
            q = r + (0.0 if term else GAMMA * V[nxt])
            qs.append((q, a, nxt, r, term, blocked, reason))
        best_q = max(x[0] for x in qs)
        chosen = next(x for x in qs if x[0] == best_q)
        policy[s] = chosen[1]
        row, col = GridWorld.to_rc(s)
        action_rows.append({
            "state": s, "row": row, "col": col,
            "best_action": chosen[1], "action_name": ACTIONS[chosen[1]][0],
            "q_value": f"{chosen[0]:.6f}", "next_state": chosen[2],
            "reward": chosen[3], "terminated": chosen[4],
            "blocked": chosen[5], "reason": chosen[6],
        })

    value_rows = []
    for s in states:
        row, col = GridWorld.to_rc(s)
        value_rows.append({
            "state": s, "row": row, "col": col,
            "value": f"{V[s]:.6f}",
            "is_goal": s == goal,
        })

    # ---------- 从所有可达非终点格执行贪心策略（用真实环境 step）----------
    reachable = sorted(reachable_states(cfg) - {goal})
    rollout_rows = []
    start_rows = []
    all_arrived = True
    max_steps_used = 0

    for start in reachable:
        env = GridWorld(MAP_PATH)
        env.position = start
        env.steps = 0
        env.terminated = False
        env.truncated = False
        arrived = False
        used = 0

        for i in range(1, MAX_STEPS + 1):
            state = env.position
            action = policy[state]
            pos, reward, term, trunc, info = env.step(action)
            used = i
            rollout_rows.append({
                "start": start, "step": i,
                "pos_before": state, "action": action,
                "action_name": info["action_name"], "pos_after": pos,
                "reward": reward, "terminated": term, "truncated": trunc,
                "blocked": info["blocked"], "reason": info["reason"],
            })
            if term or trunc:
                arrived = term
                break

        row, col = GridWorld.to_rc(start)
        start_rows.append({
            "start": start, "row": row, "col": col,
            "arrived": arrived, "steps": used, "within_50": arrived and used <= MAX_STEPS,
        })
        max_steps_used = max(max_steps_used, used)
        all_arrived = all_arrived and arrived and used <= MAX_STEPS

    # ---------- 写证据 ----------
    save_csv("iteration_log.csv", ["iter", "delta"], iter_rows)
    save_csv("value_table.csv", ["state", "row", "col", "value", "is_goal"], value_rows)
    save_csv("action_table.csv", [
        "state", "row", "col", "best_action", "action_name", "q_value",
        "next_state", "reward", "terminated", "blocked", "reason",
    ], action_rows)
    save_csv("policy_rollout.csv", [
        "start", "step", "pos_before", "action", "action_name", "pos_after",
        "reward", "terminated", "truncated", "blocked", "reason",
    ], rollout_rows)
    save_csv("start_summary.csv", [
        "start", "row", "col", "arrived", "steps", "within_50",
    ], start_rows)

    lines = [
        "能力点2 核验5 · 值迭代求解网格寻路结果",
        "=" * 60,
        f"地图: {cfg['name']} ({cfg['rows']}x{cfg['cols']}) | 起点 {cfg['start']} | 终点 {goal} | 禁区 {sorted(forbidden)}",
        f"参数: GAMMA={GAMMA} THETA={THETA} MAX_ITER={MAX_ITER} | 开发种子 2415（确定性模型，无采样）",
        f"值迭代: 第 {used_iter} 轮收敛，最终 delta={delta:.3e} | 收敛={converged}",
        f"动作表: {len(action_rows)} 个非终点状态 | 值表: {len(value_rows)} 个状态",
        f"逐起点执行: {len(reachable)} 个可达非终点格（真实 GridWorld.step）",
        f"到达: {sum(1 for r in start_rows if r['arrived'])}/{len(reachable)} | 最多步数 {max_steps_used}/{MAX_STEPS}",
        "",
        f"[{'PASS' if converged else 'FAIL'}] 迭代收敛（delta < theta）",
        f"[{'PASS' if len(action_rows) == len(states) - 1 else 'FAIL'}] 动作表覆盖全部非终点状态",
        f"[{'PASS' if all_arrived else 'FAIL'}] 所有可达非终点格 50 步内到达目标",
        "",
        f"总计: {3 if (converged and all_arrived and len(action_rows)==len(states)-1) else 2}/3 PASS",
        f"结论: 核验5 {'达标' if (converged and all_arrived and len(action_rows)==len(states)-1) else '未达标，请检查失败项'}",
    ]
    (HERE / "test_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if (converged and all_arrived and len(action_rows) == len(states) - 1) else 1


if __name__ == "__main__":
    sys.exit(main())
