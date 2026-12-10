"""Check 3: CartPole-v1 random policy.

Run from any directory:
    python ability_01_experiment_setup/check_03_cartpole_random/cartpole_random.py

Evidence is written to runs/seed<seed>/ next to this script.
"""
import csv
from pathlib import Path

import gymnasium as gym
import yaml
from gymnasium.wrappers import RecordVideo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CFG = ROOT / "config.yaml"

with open(CFG, encoding="utf-8") as f:
    cfg = yaml.safe_load(f)

seed = int(cfg["seed"])
out = HERE / "runs" / f"seed{seed}"
out.mkdir(parents=True, exist_ok=True)
video_dir = out / "videos"
video_dir.mkdir(parents=True, exist_ok=True)

ENV_SEED = seed
ACTION_SEED = seed + 10000


def run_five(env):
    rows = []
    for ep in range(5):
        # Environment seed and action-sampling seed are set separately.
        obs, info = env.reset(seed=ENV_SEED + ep)
        env.action_space.seed(ACTION_SEED + ep)
        total, steps = 0, 0
        terminated = truncated = False
        while not (terminated or truncated):
            action = env.action_space.sample()
            obs, reward, terminated, truncated, info = env.step(action)
            total += reward
            steps += 1
        rows.append([ep + 1, steps, int(total), terminated, truncated])
        print(
            f"episode {ep + 1}: return={int(total)} steps={steps} "
            f"terminated={terminated} truncated={truncated}"
        )
    return rows


def save_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["episode", "steps", "cumulative_reward", "terminated", "truncated"])
        w.writerows(rows)


env1 = gym.make("CartPole-v1", render_mode="rgb_array")
env1 = RecordVideo(env1, video_folder=str(video_dir), episode_trigger=lambda ep: ep == 0)
rows1 = run_five(env1)
env1.close()

env2 = gym.make("CartPole-v1")
rows2 = run_five(env2)
env2.close()

save_csv(out / "episodes.csv", rows1)
save_csv(out / "episodes_rerun.csv", rows2)

same = rows1 == rows2
msg = (
    f"seed={seed}; env_seed={ENV_SEED}..{ENV_SEED + 4}; "
    f"action_seed={ACTION_SEED}..{ACTION_SEED + 4}\n"
    "same-machine same-version rerun of 5 episodes: "
    f"{'CONSISTENT' if same else 'INCONSISTENT'}\n"
)
with open(out / "consistency_check.txt", "w", encoding="utf-8") as f:
    f.write(msg)
print(msg)
