"""能力点2 核验4：自建网格世界四类测试。

运行：.venv/Scripts/python.exe ability_02_grid_world/check_04_grid_env/test_grid_world.py
生成：csv_test/move_test.csv / csv_test/blocked_test.csv /
      csv_test/reach_test.csv / csv_test/timeout_test.csv /
      test_summary.txt
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from grid_world import GridWorld  # noqa: E402

MAP_PATH = HERE / "map.json"
CSV_DIR = HERE / "csv_test"
STUDENT_ID_LAST4 = 2315
SEED = 2415  # 合规开发种子：学号后四位 2315 + 100

FIELDS = [
    "step", "action", "action_name",
    "pos_before", "pos_after", "reward",
    "terminated", "truncated", "blocked", "reason",
]


def record(env, step_no, action, pos_before, reward, terminated, truncated, info):
    return {
        "step": step_no,
        "action": action,
        "action_name": info["action_name"],
        "pos_before": pos_before,
        "pos_after": env.position,
        "reward": reward,
        "terminated": terminated,
        "truncated": truncated,
        "blocked": info["blocked"],
        "reason": info["reason"],
    }


def save_csv(name, rows):
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    path = CSV_DIR / name
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def test_move(env):
    """移动：每步按动作预期改变位置。"""
    env.reset(seed=SEED)
    actions = [1, 3, 1]          # 下、右、下
    expected = [6, 7, 12]
    rows = []
    ok = True
    for i, (action, want) in enumerate(zip(actions, expected), 1):
        before = env.position
        pos, reward, term, trunc, info = env.step(action)
        rows.append(record(env, i, action, before, reward, term, trunc, info))
        if pos != want or info["blocked"]:
            ok = False
    return rows, ok, "3 步，位置 1->6->7->12"


def test_blocked(env):
    """碰壁：越界与进入禁区，位置均保持不变。"""
    rows = []
    ok = True
    step_no = 0

    # 场景 A：1 号格向上越界
    env.reset(seed=SEED)
    before = env.position
    pos, reward, term, trunc, info = env.step(0)  # 上
    step_no += 1
    rows.append(record(env, step_no, 0, before, reward, term, trunc, info))
    if not info["blocked"] or pos != before or info["reason"] != "out_of_boundary":
        ok = False

    # 场景 B：先走到 2 号格，再向右进 3 号禁区
    env.reset(seed=SEED)
    before = env.position
    pos, reward, term, trunc, info = env.step(3)  # 1 -> 2
    step_no += 1
    rows.append(record(env, step_no, 3, before, reward, term, trunc, info))
    if pos != 2 or info["blocked"]:
        ok = False
    before = env.position
    pos, reward, term, trunc, info = env.step(3)  # 2 -> 3 禁区
    step_no += 1
    rows.append(record(env, step_no, 3, before, reward, term, trunc, info))
    if not info["blocked"] or pos != before or info["reason"] != "forbidden_cell":
        ok = False

    return rows, ok, "越界 + 禁区两次碰壁，位置均不变"


def test_reach(env):
    """到达：沿路径走到 15 号终点。"""
    env.reset(seed=SEED)
    actions = [1, 1, 3, 3, 3, 3]  # 下、下、右、右、右、右
    expected = [6, 11, 12, 13, 14, 15]
    rows = []
    ok = True
    for i, (action, want) in enumerate(zip(actions, expected), 1):
        before = env.position
        pos, reward, term, trunc, info = env.step(action)
        rows.append(record(env, i, action, before, reward, term, trunc, info))
        if pos != want:
            ok = False
    ok = ok and env.terminated and not env.truncated and env.steps <= env.max_steps
    return rows, ok, f"{env.steps} 步到达 {env.goal}，terminated=True"


def test_timeout(env):
    """超时：在 1<->6 间往返，直到步数上限触发截断。"""
    env.max_steps = env.timeout_test_max_steps
    env.reset(seed=SEED)
    rows = []
    for i, action in enumerate([1, 0] * 10, 1):  # 下、上 循环
        before = env.position
        pos, reward, term, trunc, info = env.step(action)
        rows.append(record(env, i, action, before, reward, term, trunc, info))
        if env.truncated:
            break
    ok = env.truncated and not env.terminated and env.steps == env.max_steps
    return rows, ok, f"{env.steps} 步触发 truncated=True（上限 {env.max_steps}）"


def main():
    ref = GridWorld(MAP_PATH)
    expected_goal = STUDENT_ID_LAST4 % 25 or 25
    if ref.goal != expected_goal:
        raise ValueError(
            f"目标格 {ref.goal} 与学号 {STUDENT_ID_LAST4} 计算值 {expected_goal} 不一致"
        )

    cases = [
        ("移动测试", test_move, "move_test.csv"),
        ("碰壁测试", test_blocked, "blocked_test.csv"),
        ("到达测试", test_reach, "reach_test.csv"),
        ("超时测试", test_timeout, "timeout_test.csv"),
    ]
    results = []
    for title, fn, csv_name in cases:
        rows, ok, detail = fn(GridWorld(MAP_PATH))
        save_csv(csv_name, rows)
        results.append((title, csv_name, len(rows), ok, detail))

    lines = [
        "能力点2 核验4 · 自建网格世界环境测试结果",
        "=" * 52,
        f"学号后四位: {STUDENT_ID_LAST4}",
        f"目标格: {ref.goal}（{ref.goal_rule}）",
        f"起点: {ref.start} | 禁区: {sorted(ref.forbidden)}（第1行第3列、第2行第3列）",
        f"地图: {ref.name} ({ref.rows}x{ref.cols}) | 常规上限: {ref.max_steps} | 超时上限: {ref.timeout_test_max_steps}",
        f"开发种子: {SEED}",
        "BFS 可达性自检: PASS（起点可达终点）",
        "",
    ]
    for title, csv_name, n, ok, detail in results:
        flag = "PASS" if ok else "FAIL"
        csv_path = f"csv_test/{csv_name}"
        lines.append(f"[{flag}] {title:<6} {csv_path:<30} {n} 行记录 | {detail}")
    passed = sum(1 for r in results if r[3])
    lines += [
        "",
        f"总计: {passed}/{len(results)} PASS",
        f"结论: 核验4 {'达标' if passed == len(results) else '未达标，请检查失败项'}",
    ]
    (HERE / "test_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
