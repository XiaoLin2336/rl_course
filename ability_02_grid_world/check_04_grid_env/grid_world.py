"""自建 5x5 网格世界环境 (S1 地图) , 供能力点2 核验4/5/6 复用。

格号规则：左上角为 1,按行递增到 25。
    n          -> (row, col) = ((n - 1) // 5 + 1, (n - 1) % 5 + 1)
    (row, col) -> n = (row - 1) * 5 + col
动作编号:0=上, 1=下, 2=左, 3=右
"""

from __future__ import annotations

import json
from collections import deque
from pathlib import Path

ACTIONS = {
    0: ("上", -1, 0),
    1: ("下", 1, 0 ),
    2: ("左", 0, -1),
    3: ("右", 0, 1 ),
}


class GridWorld:
    """Gym 风格的确定性网格世界，提供 reset / step 接口。"""

    def __init__(self, map_path):
        self.map_path = Path(map_path)
        with self.map_path.open(encoding="utf-8") as f:
            cfg = json.load(f)
        self.name = cfg["name"]
        self.rows = cfg["rows"]
        self.cols = cfg["cols"]
        self.start = cfg["start"]
        self.goal = cfg["goal"]
        self.goal_rule = cfg["goal_rule"]
        self.forbidden = set(cfg["forbidden"])
        self.max_steps = cfg["max_steps"]
        self.timeout_test_max_steps = cfg.get("timeout_test_max_steps", self.max_steps)
        self._check_reachable()
        self.reset()

    # ---------- 坐标换算 ----------
    @staticmethod
    def to_rc(n):
        """格号 -> (行, 列)，均从 1 开始。"""
        return (n - 1) // 5 + 1, (n - 1) % 5 + 1

    @staticmethod
    def to_n(row, col):
        """(行, 列) -> 格号。"""
        return (row - 1) * 5 + col

    def _check_reachable(self):
        """构造时用 BFS 自检起点可达终点，不可达直接抛错。"""
        queue = deque([self.start])
        seen = {self.start}
        while queue:
            n = queue.popleft()
            if n == self.goal:
                return
            row, col = self.to_rc(n)
            for _name, dr, dc in ACTIONS.values():
                nr, nc = row + dr, col + dc
                if not (1 <= nr <= self.rows and 1 <= nc <= self.cols):
                    continue
                m = self.to_n(nr, nc)
                if m in self.forbidden or m in seen:
                    continue
                seen.add(m)
                queue.append(m)
        raise ValueError(
            f"地图 {self.name}: 起点 {self.start} 无法到达终点 {self.goal}"
        )

    # ---------- Gym 风格接口 ----------
    def reset(self, seed=None):
        """回到起点，清空步数与终止标志，返回观测（当前格号）。"""
        self.seed = seed
        self.position = self.start
        self.steps = 0
        self.terminated = False
        self.truncated = False
        return self.position

    def step(self, action):
        """执行一步。

        返回 (position, reward, terminated, truncated, info)。
        越界或进入禁区 -> 位置不变、blocked=True、额外罚分 -1。
        到达 goal -> terminated=True; 步数达到 max_steps -> truncated=True。
        """
        if action not in ACTIONS:
            raise ValueError(f"非法动作 {action}，只能是 0/1/2/3")
        name, dr, dc = ACTIONS[action]

        if self.terminated or self.truncated:
            return self.position, 0.0, self.terminated, self.truncated, {
                "position": self.position, "action": action, "action_name": name,
                "blocked": False, "reason": "already_done",
                "steps": self.steps, "seed": self.seed,
            }

        row, col = self.to_rc(self.position)
        nr, nc = row + dr, col + dc

        blocked = False
        reason = ""
        if not (1 <= nr <= self.rows and 1 <= nc <= self.cols):
            blocked = True
            reason = "out_of_boundary"
        else:
            nxt = self.to_n(nr, nc)
            if nxt in self.forbidden:
                blocked = True
                reason = "forbidden_cell"
            else:
                self.position = nxt

        self.steps += 1
        reward = -2 if blocked else -1  # 每步 -1，碰壁额外 -1

        if self.position == self.goal:
            self.terminated = True
            reward = 1
            reason = "reached_goal"
        elif self.steps >= self.max_steps:
            self.truncated = True
            reason = "max_steps"

        info = {
            "position": self.position,
            "action": action,
            "action_name": name,
            "blocked": blocked,
            "reason": reason,
            "steps": self.steps,
            "seed": self.seed,
        }
        return self.position, reward, self.terminated, self.truncated, info
