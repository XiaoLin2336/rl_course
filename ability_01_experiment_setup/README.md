# 能力点 1 · 实验工程配置与运行能力（基础）

> 核验 1–3 ｜ 目录 `ability_01_experiment_setup/` ｜ [返回总索引](../README.md)

## 状态总览

| 核验 | 子目录 | 内容 | 状态 |
|---|---|---|---|
| 1 | `check_01_environment/` | 独立实验环境 | 已完成 |
| 2 | `check_02_entry_and_git/` | 可修改工程入口与 Git | 已完成 |
| 3 | `check_03_cartpole_random/` | CartPole-v1 随机策略 | 已完成 |

## 核验 1 · 独立实验环境（已完成）

- **清单要求**：建立独立实验环境。按"资源与任务规格"安装依赖，检查解释器、库版本及依赖冲突。
- **达成标准**：新终端可导入所需库；`pip check` 无冲突；保存解释器路径、设备信息和 `requirements-lock.txt`。
- **证据**（相对本目录）：`check_01_environment/env_info.txt`、`check_01_environment/pip_check.log`、`check_01_environment/requirements-lock.txt`、`check_01_environment/reproduce.log`
- **复现**：`reproduce.log` 由根目录 `requirements-lock.txt` 实跑生成，UTF-8 无乱码，结尾 `No broken requirements found.` + `reproduce OK`。

## 核验 2 · 可修改工程入口（已完成）

- **清单要求**：建立可修改的工程入口。自建配置文件，集中设置环境名、种子、训练步数和输出目录，并纳入 Git。
- **达成标准**：修改种子和输出目录后配置实际生效；两次结果分目录保存；提交配置文件、运行命令及一次有效的 Git 提交记录。
- **证据**（相对本目录）：`check_02_entry_and_git/config.yaml`、`check_02_entry_and_git/run.py`、`check_02_entry_and_git/run_commands.txt`、`check_02_entry_and_git/git_log.txt`、`check_02_entry_and_git/config_used_seed2415.txt`、`check_02_entry_and_git/config_used_seed2416.txt`
- **说明**：学号后四位 2315 → 开发种子 2415–2424，本核验用 2415 / 2416；`git_log.txt` 在 rebase 后重新导出过，哈希有效。

## 核验 3 · CartPole-v1 随机策略（已完成）

- **清单要求**：运行 CartPole-v1 随机策略。编写 reset/step 循环，完成并记录 5 个回合，再以相同种子重跑。[R2]
- **达成标准**：逐回合输出累计回报、步数、terminated/truncated；环境与动作采样分别设种子；同机同版本重跑轨迹一致，保存一段回放。
- **证据**（相对本目录）：`check_03_cartpole_random/cartpole_random.py`、`check_03_cartpole_random/runs/seed2415/episodes.csv`、`check_03_cartpole_random/runs/seed2415/episodes_rerun.csv`、`check_03_cartpole_random/runs/seed2415/consistency_check.txt`、`check_03_cartpole_random/runs/seed2415/videos/rl-video-episode-0.mp4`
- **复现命令**（工程根目录）：`.venv\Scripts\python.exe ability_01_experiment_setup\check_03_cartpole_random\cartpole_random.py`
- **结果**：5 回合，两次轨迹完全一致（`CONSISTENT`）。

## 种子规则

开发种子 `ID4 + 100~109` = **2415–2424**；验收种子 `ID4 + 1000~1009` = **3315–3324**（ID4 = 2315）。
