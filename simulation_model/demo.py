"""
demo.py：示範「一位玩家」的抽卡過程，一抽一抽印出來
（給簡報用，讓大家看懂保底和 50/50 怎麼運作）
"""

import numpy as np

import config
from gacha import FiftyFiftyPool


def one_player_story(seed=1):
    pool = FiftyFiftyPool(config.BASE_RATE, config.HARD_PITY,
                          config.SOFT_PITY_START, config.SOFT_PITY_STEP)
    rng = np.random.default_rng(seed)

    pity = 0              # 距離上一隻 5 星抽了幾次
    guaranteed = False    # 下一隻 5 星是否保證限定
    total = 0             # 總抽數

    while True:
        total += 1
        pity += 1
        rate = float(pool.five_star_rate(pity))

        if rng.random() < rate:                       # 出 5 星了！
            if guaranteed or rng.random() < config.LIMITED_CHANCE:
                print(f"第 {total} 抽（保底計數 {pity}，機率 {rate:.1%}）：抽到限定角色！")
                break
            print(f"第 {total} 抽（保底計數 {pity}，機率 {rate:.1%}）：出 5 星但歪了，下一隻必定限定")
            guaranteed = True
            pity = 0
        elif pity % 10 == 0:                          # 每 10 抽報告一次進度
            print(f"第 {total} 抽：還沒出 5 星（這抽機率 {rate:.1%}）")

    print(f"\n這位玩家總共花了 {total} 抽")


if __name__ == "__main__":
    # seed=1 剛好是「歪過一次」的例子；改成別的數字可以看別位玩家的運氣
    one_player_story(seed=1)
