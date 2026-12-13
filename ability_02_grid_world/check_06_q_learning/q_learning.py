"""能力点2 核验6：Q-learning 求解网格寻路。

复用核验4的 grid_world.py / map.json，执行真实 ε-greedy 采样与 Q 值更新。
训练后导出 Q 表、训练曲线、失败轨迹；从所有可达非终点格执行贪心策略测试。

运行（工程根目录 D:\\work\\rl_course）：
  .venv\\Scripts\\python.exe ability_02_grid_world\\check_06_q_learning\\q_learning.py
"""
from __future__ import annotations

import csv
import json
import random
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRID_DIR = HERE.parent / "check_04_grid_env"
sys.path.insert(0, str(GRID_DIR))
from grid_world import GridWorld, ACTIONS  # noqa: E402

MAP_PATH = GRID_DIR / "map.json"
CSV_DIR = HERE / "csv_test"

STUDENT_ID_LAST4 = 2315
SEED = 2415            # 合规开发种子 ID4+100
EPISODES = 1000
ALPHA = 0.1            # 学习率
GAMMA = 0.9            # 折扣
EPS_START = 1.0
EPS_END = 0.05
PASS_RATE = 0.8
STEP_LIMIT = 50
N_ACTIONS = len(ACTIONS)

F_TRAJ = ["episode", "step", "action", "action_name", "pos_before", "pos_after",
          "reward", "terminated", "truncated", "blocked", "reason"]
F_CURVE = ["episode", "epsilon", "start", "steps", "total_reward", "success", "reason"]
F_Q = ["state", "state_rc", "action", "action_name", "q_value", "is_optimal"]
F_ROLL = ["start", "step", "action", "action_name", "pos_before", "pos_after",
          "reward", "terminated", "truncated", "blocked", "reason", "arrived", "steps_used"]
F_START = ["start", "arrived", "steps_used", "total_reward", "reason"]


def load_cfg():
    with MAP_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def reachable_non_terminal(cfg):
    rows, cols = cfg["rows"], cfg["cols"]
    forbidden = set(cfg["forbidden"])
    goal = cfg["goal"]
    to_rc = lambda n: ((n - 1) // cols + 1, (n - 1) % cols + 1)
    to_n = lambda r, c: (r - 1) * cols + c
    seen, q = set(), deque([cfg["start"]])
    while q:
        n = q.popleft()
        if n in seen:
            continue
        seen.add(n)
        r, c = to_rc(n)
        for _nm, dr, dc in ACTIONS.values():
            nr, nc = r + dr, c + dc
            if 1 <= nr <= rows and 1 <= nc <= cols and to_n(nr, nc) not in forbidden:
                q.append(to_n(nr, nc))
    return sorted(n for n in seen if n != goal and n not in forbidden)


def qval(q, s, a):
    return q.get((s, a), 0.0)


def eps_at(ep):
    return EPS_START + (EPS_END - EPS_START) * ep / (EPISODES - 1) if EPISODES > 1 else EPS_END


def explore_action(q, s, eps, rng):
    if rng.random() < eps:
        return rng.randrange(N_ACTIONS)
    vals = [qval(q, s, a) for a in range(N_ACTIONS)]
    m = max(vals)
    return rng.choice([a for a, v in enumerate(vals) if v == m])


def greedy_action(q, s):
    vals = [qval(q, s, a) for a in range(N_ACTIONS)]
    m = max(vals)
    return next(a for a, v in enumerate(vals) if v == m)


def step_row(ep, t, before, action, reward, term, trunc, info):
    return {"episode": ep, "step": t, "action": action, "action_name": info["action_name"],
            "pos_before": before, "pos_after": info["position"], "reward": reward,
            "terminated": term, "truncated": trunc, "blocked": info["blocked"],
            "reason": info["reason"]}


def train(env, states, rng):
    q, curve, failed = {}, [], []
    for ep in range(1, EPISODES + 1):
        eps = eps_at(ep - 1)
        start = rng.choice(states)
        env.reset(seed=SEED)
        env.position = start
        traj, reached, reason = [], False, "max_steps"
        for t in range(1, STEP_LIMIT + 1):
            before = env.position
            a = explore_action(q, before, eps, rng)
            pos, r, term, trunc, info = env.step(a)
            best_next = 0.0 if term else max(qval(q, pos, aa) for aa in range(N_ACTIONS))
            old = qval(q, before, a)
            q[(before, a)] = old + ALPHA * (r + GAMMA * best_next - old)
            traj.append(step_row(ep, t, before, a, r, term, trunc, info))
            if term:
                reached, reason = True, "reached_goal"
                break
            if trunc:
                reason = info["reason"]
                break
        curve.append({"episode": ep, "epsilon": round(eps, 4), "start": start,
                      "steps": len(traj), "total_reward": sum(x["reward"] for x in traj),
                      "success": reached, "reason": reason})
        if not reached:
            failed.extend(traj)          # 失败轨迹全部保留，不丢弃
    return q, curve, failed


def greedy_test(env, q, states):
    roll, summary = [], []
    for start in states:
        env.reset(seed=SEED)
        env.position = start
        traj, reason = [], "max_steps"
        for t in range(1, STEP_LIMIT + 1):
            before = env.position
            a = greedy_action(q, before)
            pos, r, term, trunc, info = env.step(a)
            row = step_row(start, t, before, a, r, term, trunc, info)
            row.pop("episode", None)   # 贪心轨迹用 start 标识起点，不需要 episode 列
            row["start"] = start
            traj.append(row)
            if term:
                reason = "reached_goal"
                break
            if trunc:
                reason = info["reason"]
                break
        arrived = env.terminated
        for row in traj:
            row["arrived"] = arrived
            row["steps_used"] = len(traj)
        roll.extend(traj)
        summary.append({"start": start, "arrived": arrived, "steps_used": len(traj),
                        "total_reward": sum(x["reward"] for x in traj), "reason": reason})
    return roll, summary


def save_csv(name, fields, rows):
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    with (CSV_DIR / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    cfg = load_cfg()
    expected = STUDENT_ID_LAST4 % 25 or 25
    assert cfg["goal"] == expected, f"目标格不一致 {cfg['goal']} vs {expected}"
    states = reachable_non_terminal(cfg)
    rng = random.Random(SEED)
    env = GridWorld(MAP_PATH)

    q, curve, failed = train(env, states, rng)
    roll, summary = greedy_test(env, q, states)

    qrows = []
    for s in sorted(states + [cfg["goal"]]):
        rc = GridWorld.to_rc(s)
        vals = [qval(q, s, a) for a in range(N_ACTIONS)]
        m = max(vals)
        for a in range(N_ACTIONS):
            qrows.append({"state": s, "state_rc": f"({rc[0]},{rc[1]})",
                          "action": a, "action_name": ACTIONS[a][0],
                          "q_value": round(qval(q, s, a), 6),
                          "is_optimal": qval(q, s, a) == m})
    save_csv("q_table.csv", F_Q, qrows)
    save_csv("training_curve.csv", F_CURVE, curve)
    save_csv("failed_trajectories.csv", F_TRAJ, failed)
    save_csv("greedy_rollout.csv", F_ROLL, roll)
    save_csv("start_summary.csv", F_START, summary)

    arrived = sum(1 for r in summary if r["arrived"])
    rate = arrived / len(states)
    avg_steps = sum(r["steps_used"] for r in summary) / len(states)
    fail_ep = sum(1 for r in curve if not r["success"])
    passed = rate >= PASS_RATE

    cfg_txt = [
        "能力点2 核验6 · Q-learning 训练配置", "=" * 44,
        f"学号后四位: {STUDENT_ID_LAST4}",
        f"目标格: {cfg['goal']}（{cfg['goal_rule']}）",
        f"起点: {cfg['start']} | 禁区: {sorted(cfg['forbidden'])}",
        f"地图: {cfg['name']} ({cfg['rows']}x{cfg['cols']})",
        f"开发种子: {SEED}", f"训练回合 EPISODES: {EPISODES}",
        f"学习率 ALPHA: {ALPHA} | 折扣 GAMMA: {GAMMA}",
        f"探索率 EPS: {EPS_START} -> {EPS_END}（线性衰减）",
        f"步数上限: {STEP_LIMIT} | 达标到达率: {PASS_RATE:.0%}",
        "动作: 0=上 1=下 2=左 3=右",
        "训练起点: 每回合从可达非终点格随机采样",
    ]
    (HERE / "train_config.txt").write_text("\n".join(cfg_txt) + "\n", encoding="utf-8")

    summary_txt = [
        "能力点2 核验6 · Q-learning 测试结果", "=" * 52,
        f"可达非终点格: {len(states)} 个",
        f"贪心策略到达: {arrived}/{len(states)}（{rate:.1%}）",
        f"平均步数: {avg_steps:.2f}（门槛 ≤{STEP_LIMIT}）",
        f"训练失败回合: {fail_ep}/{EPISODES}（轨迹已保留于 failed_trajectories.csv）",
        f"[{'PASS' if passed else 'FAIL'}] 到达率 ≥{PASS_RATE:.0%}",
        f"[{'PASS' if all(r['steps_used'] <= STEP_LIMIT for r in summary) else 'FAIL'}] 全部到达回合 ≤{STEP_LIMIT} 步",
        f"[{'PASS' if failed else 'FAIL'}] 失败轨迹已保留（{len(failed)} 行）",
        "", f"总计: {'达标' if passed else '未达标'}",
    ]
    (HERE / "test_summary.txt").write_text("\n".join(summary_txt) + "\n", encoding="utf-8")
    print("\n".join(summary_txt))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
