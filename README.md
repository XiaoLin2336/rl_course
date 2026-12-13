# 强化学习课程工程（能力自查 2027版）

本仓库对应《强化学习》课程能力自查清单（10 个能力点 / 30 项核验）。
目录按「能力点 → 核验项」两级组织，每个核验项一个独立目录，证据就地存放，便于自查填写与现场复现。

**本文件是总索引。每个能力点有自己的 README，点下方链接进入查看该能力点的要求、状态、证据与复现命令。**

- 环境：Windows / Ubuntu 64 位 · Python 3.12（venv 隔离）· PyTorch CPU 版
- 依赖锁定：`requirements-lock.txt`（工程根目录）
- 核验项编号 1–30 与清单 B 列一致：能力点 N 的第 k 项 = 核验号 3×(N-1)+k

## 能力点索引

| 能力点 | 说明文档 | 核验 | 完成度 |
|---|---|---|---|
| 1 实验工程配置与运行 | [ability_01_experiment_setup/README.md](ability_01_experiment_setup/README.md) | 1–3 | 3/3 已完成 |
| 2 网格寻路策略实现 | [ability_02_grid_world/README.md](ability_02_grid_world/README.md) | 4–6 | 2/3（核验4、5已完成） |
| 3 移动机器人训练环境构建 | [ability_03_mobile_robot/README.md](ability_03_mobile_robot/README.md) | 7–9 | 0/3 |
| 4 PPO 策略训练与独立评估 | [ability_04_ppo_cartpole/README.md](ability_04_ppo_cartpole/README.md) | 10–12 | 0/3 |
| 5 机器人训练调试与改进 | [ability_05_robot_debug/README.md](ability_05_robot_debug/README.md) | 13–15 | 0/3 |
| 6 机械臂到点控制训练 | [ability_06_reacher_arm/README.md](ability_06_reacher_arm/README.md) | 16–18 | 0/3 |
| 7 物理仿真导航策略训练 | [ability_07_pointmaze_nav/README.md](ability_07_pointmaze_nav/README.md) | 19–21 | 0/3 |
| 8 控制工程复现与交付 | [ability_08_repro_delivery/README.md](ability_08_repro_delivery/README.md) | 22–24 | 0/3 |
| 9 算法对比与稳健策略部署（进阶） | [ability_09_advanced_robust/README.md](ability_09_advanced_robust/README.md) | 25–27 | 0/3 |
| 10 足式与人形机器人控制（进阶） | [ability_10_leg_humanoid/README.md](ability_10_leg_humanoid/README.md) | 28–30 | 0/3 |

---

## 1. 安装（Installation）

```powershell
cd D:\work\rl_course
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-lock.txt
pip check
```

`pip check` 应输出 `No broken requirements found.`

## 2. 训练（Training）

公共训练/评估入口放在工程根目录 `train.py` / `evaluate.py`（随能力点 4 及之后补齐）。
各核验项自有脚本放在对应 `check_XX_*` 目录内，脚本以自身位置定位输入输出，可在任意工作目录运行。

当前已实现的脚本：

| 核验 | 命令（在工程根目录执行） |
|---|---|
| 核验 3 · CartPole 随机策略 | `.venv\Scripts\python.exe ability_01_experiment_setup\check_03_cartpole_random\cartpole_random.py` |
| 核验 4 · 网格世界四类测试 | `.venv\Scripts\python.exe ability_02_grid_world\check_04_grid_env\test_grid_world.py` |
| 核验 5 · 值迭代求解网格寻路 | `.venv\Scripts\python.exe ability_02_grid_world\check_05_value_iteration\value_iteration.py` |

运行的配置来自根目录 `config.yaml`（环境名、种子、训练步数、输出目录），集中管理。

## 3. 推理 / 评估（Inference & Evaluation）

独立推理入口 `evaluate.py` 随能力点 4 补齐；ONNX 独立推理随核验 27 补齐。
推理阶段不调用 `learn`、不更新模型（清单硬性要求）。

---

## 4. 证据索引（Evidence Index）

路径相对本仓库根目录，与自查清单 F 列填写一致。

### 能力点 1 · 实验工程配置与运行能力（基础，核验 1–3）

| 核验 | 目录 | 证据文件 / 相对路径 | 状态 |
|---|---|---|---|
| 1 独立实验环境 | `ability_01_experiment_setup/check_01_environment/` | `env_info.txt`、`pip_check.log`、`requirements-lock.txt`、`reproduce.log` | 已完成 |
| 2 可修改工程入口 | `ability_01_experiment_setup/check_02_entry_and_git/` | `config.yaml`、`run.py`、`run_commands.txt`、`git_log.txt`、`config_used_seed2415.txt`、`config_used_seed2416.txt` | 已完成 |
| 3 CartPole 随机策略 | `ability_01_experiment_setup/check_03_cartpole_random/` | `cartpole_random.py`、`runs/seed2415/episodes.csv`、`runs/seed2415/episodes_rerun.csv`、`runs/seed2415/consistency_check.txt`、`runs/seed2415/videos/rl-video-episode-0.mp4` | 已完成 |

### 能力点 2 · 网格寻路策略实现能力（基础，核验 4–6）

| 核验 | 目录 | 证据文件 / 相对路径 | 状态 |
|---|---|---|---|
| 4 自建网格世界环境 | `ability_02_grid_world/check_04_grid_env/` | `map.json`、`grid_world.py`、`test_grid_world.py`、`csv_test/move_test.csv`、`csv_test/blocked_test.csv`、`csv_test/reach_test.csv`、`csv_test/timeout_test.csv`、`test_summary.txt` | 已完成 |
| 5 值迭代求解网格寻路 | `ability_02_grid_world/check_05_value_iteration/` | `value_iteration.py`、`csv_test/iteration_log.csv`、`csv_test/value_table.csv`、`csv_test/action_table.csv`、`csv_test/policy_rollout.csv`、`csv_test/start_summary.csv`、`test_summary.txt` | 已完成 |
| 6 Q-learning 求解网格寻路 | `ability_02_grid_world/check_06_q_learning/` | — | 待完成 |

### 能力点 3–10（规划，核验 7–30）

| 能力点 | 目录 | 核验项子目录 | 属性 |
|---|---|---|---|
| 3 移动机器人训练环境构建 | `ability_03_mobile_robot/` | check_07_diff_drive_env <br> check_08_gymnasium_check <br> check_09_reward_termination | 基础 |
| 4 PPO 策略训练与独立评估 | `ability_04_ppo_cartpole/` | check_10_ppo_train <br> check_11_independent_eval <br> check_12_standalone_inference | 基础 |
| 5 机器人训练调试与改进 | `ability_05_robot_debug/` | check_13_ppo_reach <br> check_14_reward_ablation <br> check_15_fault_injection | 基础 |
| 6 机械臂到点控制训练 | `ability_06_reacher_arm/` | check_16_obs_action <br> check_17_sac_train <br> check_18_frozen_eval | 基础 |
| 7 物理仿真导航策略训练 | `ability_07_pointmaze_nav/` | check_19_env <br> check_20_sac_train <br> check_21_generalization | 基础 |
| 8 控制工程复现与交付 | `ability_08_repro_delivery/` | check_22_git_project <br> check_23_clean_env_repro <br> check_24_delivery_demo | 基础 |
| 9 算法对比与稳健策略部署 | `ability_09_advanced_robust/` | check_25_crossq_sac <br> check_26_action_gain <br> check_27_onnx_deploy | 进阶 |
| 10 足式与人形机器人控制 | `ability_10_leg_humanoid/` | check_28_ant_forward <br> check_29_ant_velocity <br> check_30_humanoid | 进阶 |

各核验目录已随能力点 README 建立索引；做到哪项就把该项证据填进对应目录，并在上表更新状态与相对路径（占位文件 `.gitkeep` 已全部移除，目录以本索引和分册 README 为准）。

---

## 5. 种子规则（清单要求）

- 开发种子（调参）：`ID4 + 100 ~ 109`，ID4 为学号后四位
- 验收种子（最终评估）：`ID4 + 1000 ~ 1009`
- 环境与动作采样分别设种子；不得挑选成功回合或丢弃失败轨迹

## 6. 提交

结课时提交：本清单 + 本工程仓库（README + 证据索引）+ 交付包 + 复现日志。
证据路径一律用相对路径，不得出现个人绝对路径。
