# 能力点 2 · 网格寻路策略实现能力（基础）

> 核验 4–6 ｜ 目录 `ability_02_grid_world/` ｜ [返回总索引](../README.md)

## 状态总览

| 核验 | 子目录 | 内容 | 状态 |
|---|---|---|---|
| 4 | `check_04_grid_env/` | 自建 5×5 网格世界环境 | 已完成 |
| 5 | `check_05_value_iteration/` | 值迭代求解网格寻路 | 已完成 |
| 6 | `check_06_q_learning/` | Q-learning 求解网格寻路 | 已完成 |

## 核验 4 · 自建网格世界环境（已完成）

- **清单要求**：参考赵世钰教材网格世界，按 S1 地图自建 5×5 网格。格子从左上角起按行编为 1–25 号；学号后四位除以 25 的余数即目标格号，余数为 0 时取 25；若该格是禁区或 1 号起点格则顺延。运行移动、碰壁、到达和超时测试。[R1]
- **达成标准**：目标格与本人学号对应且可达；碰壁后位置不变；到达与超时均有记录。提交地图 JSON、环境代码和测试结果。
- **本人参数**：ID4 = 2315，2315 mod 25 = **15** → 目标格 15（第 3 行第 5 列），非禁区非起点，无需顺延。起点 1；禁区 3、8（第 1 行第 3 列、第 2 行第 3 列）；开发种子 2415。
- **文件**（相对本目录）：
  - `check_04_grid_env/map.json` — 地图数据（起点/终点/禁区/步数上限）
  - `check_04_grid_env/grid_world.py` — Gym 风格环境，`reset` / `step`，动作 0=上 1=下 2=左 3=右；越界或进禁区位置不变并额外罚分；构造时 BFS 自检可达性
  - `check_04_grid_env/test_grid_world.py` — 四类测试脚本，CSV 写入 `csv_test/`
  - `check_04_grid_env/csv_test/move_test.csv` — 移动：`1→6→7→12`，3 步
  - `check_04_grid_env/csv_test/blocked_test.csv` — 碰壁：1 号向上越界、2 号向右进 3 号禁区，位置均不变
  - `check_04_grid_env/csv_test/reach_test.csv` — 到达：`1→6→11→12→13→14→15`，6 步，`terminated=True`
  - `check_04_grid_env/csv_test/timeout_test.csv` — 超时：1↔6 往返 10 步，`truncated=True`
  - `check_04_grid_env/test_summary.txt` — 4/4 PASS 汇总
- **复现命令**（工程根目录）：`.venv\Scripts\python.exe ability_02_grid_world\check_04_grid_env\test_grid_world.py`
- **结果**：4/4 PASS；重跑后 5 个证据文件 SHA-256 全部一致，现场可复现。

## 核验 5 · 值迭代求解网格寻路（已完成）

- **清单要求**：在第 4 项网格上实现值迭代，输出动作表，并从所有可达非终点格逐一执行策略。
- **达成标准**：每个起点均在 50 步内到达目标；动作表、迭代停止记录和逐起点路径可核验，不以公式推导代替运行。
- **实现**：复用第 4 项的 `map.json` 与 `grid_world.py`（同一网格）；从环境推导确定性 MDP 模型做值迭代（GAMMA=0.9，THETA=1e-9），第 7 轮收敛（delta=0）；策略验证调用**真实 `GridWorld.step`** 从 22 个可达非终点格逐一执行，不是公式推导。
- **结果**：22/22 起点全部到达目标 15，最多 6 步（≤50）；起点 1 走最短路径 `1→6→11→12→13→14→15`。
- **文件**（相对本目录）：
  - `check_05_value_iteration/value_iteration.py` — 值迭代与验证脚本
  - `check_05_value_iteration/csv_test/iteration_log.csv` — 迭代停止记录（7 轮 delta 递减至 0）
  - `check_05_value_iteration/csv_test/value_table.csv` — 23 个状态的值
  - `check_05_value_iteration/csv_test/action_table.csv` — 22 个非终点状态的动作表
  - `check_05_value_iteration/csv_test/policy_rollout.csv` — 逐起点逐回合执行路径
  - `check_05_value_iteration/csv_test/start_summary.csv` — 每个起点的到达结果
  - `check_05_value_iteration/test_summary.txt` — 3/3 PASS 汇总
- **复现命令**（工程根目录）：`.venv\Scripts\python.exe ability_02_grid_world\check_05_value_iteration\value_iteration.py`
- **稳定性**：重跑后 6 个证据文件 SHA-256 全部一致，现场可复现。

## 核验 6 · Q-learning 求解网格寻路（已完成）

- **清单要求**：在同一网格上实现 Q-learning，保存 Q 表、训练曲线及贪心策略轨迹。
- **达成标准**：实际执行采样与 Q 值更新；从所有可达非终点格测试，至少 80% 在 50 步内到达；保留失败轨迹与训练配置。
- **实现**：复用第 4 项的 `map.json` 与 `grid_world.py`（同一网格）；ε-greedy 采样 + Q 值更新（ALPHA=0.1，GAMMA=0.9，ε 从 1.0 线性衰减到 0.05，每回合从可达非终点格随机起点，1000 回合，种子 2415）；训练后冻结 Q 表，用贪心策略从真实 `GridWorld.step` 逐一测试。
- **结果**：22/22 起点全部到达目标 15（100%，门槛 80%），平均 3.32 步（≤50）；1000 回合中 51 个失败回合（早期探索，编号 1–313）的 2550 行逐步轨迹全部保留，未丢弃失败回合。
- **文件**（相对本目录）：
  - `check_06_q_learning/q_learning.py` — Q-learning 训练与验证脚本
  - `check_06_q_learning/csv_test/q_table.csv` — 收敛后的 Q 表（状态×动作）
  - `check_06_q_learning/csv_test/training_curve.csv` — 1000 回合逐回合回报/步数/成功标志
  - `check_06_q_learning/csv_test/failed_trajectories.csv` — 51 个失败回合的 2550 行逐步轨迹
  - `check_06_q_learning/csv_test/greedy_rollout.csv` — 22 个起点的贪心策略逐步轨迹
  - `check_06_q_learning/csv_test/start_summary.csv` — 每个起点的到达结果（22 行全 True）
  - `check_06_q_learning/train_config.txt` — 超参与种子 2415
  - `check_06_q_learning/test_summary.txt` — 3/3 PASS 汇总
- **复现命令**（工程根目录）：`.venv\Scripts\python.exe ability_02_grid_world\check_06_q_learning\q_learning.py`
- **稳定性**：重跑后 7 个证据文件 SHA-256 全部一致，现场可复现。

## 种子规则

开发种子 `ID4 + 100~109` = **2415–2424**；验收种子 `ID4 + 1000~1009` = **3315–3324**（ID4 = 2315）。
