"""
gacha.py：卡池類別（物件導向）

四種卡池一層一層「繼承」，每一層只多加一種機制：
    BasicPool       無保底：每抽固定 0.6%
    HardPityPool    ＋硬保底：第 90 抽必出 5 星
    SoftPityPool    ＋軟保底：第 74 抽起機率逐抽上升
    FiftyFiftyPool  ＋50/50：出 5 星只有一半機率是限定，歪了下次必中

每個類別都有 five_star_rate()，子類別會「覆寫」它（多型），
所以 simulate() 只要寫一次，四種卡池都能共用。
"""

import numpy as np


class BasicPool:
    """無保底卡池：每一抽都是固定機率。"""

    name = "無保底"
    has_fifty_fifty = False      # 這個卡池有沒有 50/50 機制

    def __init__(self, base_rate):
        self.base_rate = base_rate

    def five_star_rate(self, pity):
        """
        回傳「這一抽」出 5 星的機率。
        pity：距離上一隻 5 星，這是第幾抽（1, 2, 3, ...）。
              可以是一個數字，也可以是 NumPy 陣列（一次算很多位玩家）。
        """
        pity = np.asarray(pity)
        return np.full(pity.shape, self.base_rate, dtype=float)

    def simulate(self, n_players, rng, limited_chance=0.5):
        """
        模擬 n_players 位玩家，每人一直抽到拿到限定角色為止。
        用 NumPy 陣列一次處理所有玩家：每跑一圈 while，所有「還沒抽到」的人各抽一次。

        回傳兩個陣列（長度都是 n_players）：
            pulls：每位玩家總共花了幾抽
            lost：每位玩家途中有沒有「歪」過（抽到非限定 5 星）
        """
        pulls = np.zeros(n_players, dtype=int)         # 每人目前總抽數
        pity = np.zeros(n_players, dtype=int)          # 距離上一隻 5 星抽了幾次
        guaranteed = np.zeros(n_players, dtype=bool)   # 下一隻 5 星是否保證限定
        lost = np.zeros(n_players, dtype=bool)         # 有沒有歪過
        done = np.zeros(n_players, dtype=bool)         # 已經抽到限定角色了嗎

        while not done.all():
            active = ~done                  # 還在抽的玩家
            pulls[active] += 1
            pity[active] += 1

            # 1. 這一抽有沒有出 5 星？
            rate = self.five_star_rate(pity)
            got_five_star = active & (rng.random(n_players) < rate)

            # 2. 出 5 星的話，是不是限定角色？
            if self.has_fifty_fifty:
                win = guaranteed | (rng.random(n_players) < limited_chance)
            else:
                win = np.ones(n_players, dtype=bool)   # 沒有 50/50：5 星就是限定

            got_limited = got_five_star & win
            got_other = got_five_star & ~win      # 歪了

            # 3. 更新每位玩家的狀態
            lost[got_other] = True
            guaranteed[got_other] = True          # 歪了 → 下一隻必定限定
            pity[got_five_star] = 0               # 出了 5 星，保底計數歸零
            done[got_limited] = True

        return pulls, lost

    def expected_five_star_pulls(self, max_pulls=5000):
        """
        用公式算「抽到第一隻 5 星」的理論平均抽數，拿來檢查模擬對不對。
        第 k 抽才出 5 星的機率 = 前 k-1 抽都沒出 × 第 k 抽出。
        """
        k = np.arange(1, max_pulls + 1)
        rate = self.five_star_rate(k)
        not_yet = np.cumprod(1 - rate)                          # 抽完第 k 抽仍沒出的機率
        survive_before = np.concatenate(([1.0], not_yet[:-1]))  # 抽第 k 抽「之前」還沒出的機率
        prob_first_at_k = survive_before * rate
        return float(np.sum(k * prob_first_at_k))

    def expected_limited_pulls(self, limited_chance=0.5):
        """拿到限定角色的理論平均抽數。"""
        e5 = self.expected_five_star_pulls()
        if self.has_fifty_fifty:
            # 一定要抽 1 隻 5 星；有 (1 - 中獎率) 的機率歪掉，要再抽 1 隻
            return e5 * (1 + (1 - limited_chance))
        return e5


class HardPityPool(BasicPool):
    """＋硬保底：抽到第 hard_pity 抽還沒出，就一定出 5 星。"""

    name = "硬保底"

    def __init__(self, base_rate, hard_pity):
        super().__init__(base_rate)
        self.hard_pity = hard_pity

    def five_star_rate(self, pity):
        pity = np.asarray(pity)
        rate = super().five_star_rate(pity)
        return np.where(pity >= self.hard_pity, 1.0, rate)


class SoftPityPool(HardPityPool):
    """＋軟保底：從第 soft_start 抽開始，每抽機率再加 step。"""

    name = "軟保底"

    def __init__(self, base_rate, hard_pity, soft_start, step):
        super().__init__(base_rate, hard_pity)
        self.soft_start = soft_start
        self.step = step

    def five_star_rate(self, pity):
        pity = np.asarray(pity)
        extra = np.maximum(0, pity - self.soft_start + 1) * self.step
        rate = np.minimum(self.base_rate + extra, 1.0)       # 機率最多 100%
        return np.where(pity >= self.hard_pity, 1.0, rate)


class FiftyFiftyPool(SoftPityPool):
    """＋50/50：機率跟軟保底一樣，但 5 星只有一半是限定（歪了下次必中）。"""

    name = "軟保底＋50/50"
    has_fifty_fifty = True


def build_pools(cfg):
    """依照 config 的參數，建立四種卡池，回傳一個 list。"""
    return [
        BasicPool(cfg.BASE_RATE),
        HardPityPool(cfg.BASE_RATE, cfg.HARD_PITY),
        SoftPityPool(cfg.BASE_RATE, cfg.HARD_PITY, cfg.SOFT_PITY_START, cfg.SOFT_PITY_STEP),
        FiftyFiftyPool(cfg.BASE_RATE, cfg.HARD_PITY, cfg.SOFT_PITY_START, cfg.SOFT_PITY_STEP),
    ]
