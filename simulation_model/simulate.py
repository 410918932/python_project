"""
simulate.py：跑模擬，把每位玩家的結果存成 CSV
"""

import os

import numpy as np
import pandas as pd

import config
from gacha import build_pools


def run_simulation(cfg=config):
    """四種卡池各模擬 N_PLAYERS 位玩家，回傳一個 DataFrame。"""
    rng = np.random.default_rng(cfg.RANDOM_SEED)
    tables = []

    for pool in build_pools(cfg):
        print(f"模擬中：{pool.name}（{cfg.N_PLAYERS:,} 位玩家）...")
        pulls, lost = pool.simulate(cfg.N_PLAYERS, rng, cfg.LIMITED_CHANCE)

        table = pd.DataFrame({
            "pool": pool.name,                       # 卡池種類
            "player": np.arange(1, cfg.N_PLAYERS + 1),
            "pulls": pulls,                          # 拿到限定角色總共花了幾抽
            "lost_fifty_fifty": lost,                # 途中有沒有歪過
        })
        tables.append(table)

    return pd.concat(tables, ignore_index=True)


def save_results(df, cfg=config):
    """把模擬結果存到 results/simulation_results.csv，回傳檔案路徑。"""
    os.makedirs(cfg.RESULTS_DIR, exist_ok=True)
    path = os.path.join(cfg.RESULTS_DIR, "simulation_results.csv")
    df.to_csv(path, index=False, encoding="utf-8-sig")   # utf-8-sig：Excel 打開中文不會亂碼
    print(f"已存檔：{path}")
    return path


if __name__ == "__main__":
    save_results(run_simulation())
