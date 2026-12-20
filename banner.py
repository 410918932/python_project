"""
banner.py：卡池類別（物件導向：繼承＋多型）

    Banner          父類別：機率、保底、抽 4 星和 3 星的規則都寫在這裡
    StandardBanner  常駐池：出 5 星時，從常駐 5 星裡隨機一隻
    LimitedBanner   限定池：出 5 星時有 50/50，歪了下次必定限定

兩個子類別只覆寫 pick_five_star()（多型），其他規則全部共用父類別。
"""

import random

import settings


class Banner:
    key = "base"          # 存檔用的代號
    name = "卡池"         # 顯示給玩家看的名字

    def __init__(self, characters, gems):
        # characters：從 characters.csv 讀進來的 list，每個元素是一個 dict
        self.limited = [c for c in characters if c["type"] == "limited"]
        self.standard_five = [c for c in characters if c["type"] == "standard"]
        self.four_stars = [c for c in characters if c["rarity"] == "4"]
        self.gems = gems  # 3 星獎勵（寶石）的 list

    def five_star_rate(self, pity):
        """第 pity 抽（距離上一隻 5 星）出 5 星的機率。"""
        if pity >= settings.HARD_PITY:
            return 1.0
        if pity >= settings.SOFT_PITY_START:
            extra = (pity - settings.SOFT_PITY_START + 1) * settings.SOFT_PITY_STEP
            return min(1.0, settings.FIVE_STAR_RATE + extra)
        return settings.FIVE_STAR_RATE

    def pick_five_star(self, player):
        """決定抽到哪一隻 5 星，交給子類別實作。"""
        raise NotImplementedError

    def pull(self, player):
        """抽一次，回傳一個 dict 描述抽到什麼。"""
        counter = player.pity[self.key]    # 這個卡池的保底計數，例如 {"five": 3, "four": 3}
        counter["five"] += 1
        counter["four"] += 1

        # 1. 先判斷 5 星
        if random.random() < self.five_star_rate(counter["five"]):
            pity_at = counter["five"]
            character, result = self.pick_five_star(player)
            counter["five"] = 0
            counter["four"] = 0
            return {"rarity": 5, "name": character["name"], "title": character["title"],
                    "quote": character["quote"], "pity": pity_at, "result": result}

        # 2. 再判斷 4 星（10 抽保底）
        if counter["four"] >= settings.FOUR_STAR_PITY or random.random() < settings.FOUR_STAR_RATE:
            character = random.choice(self.four_stars)
            counter["four"] = 0
            return {"rarity": 4, "name": character["name"], "title": character["title"],
                    "quote": character["quote"], "pity": "", "result": ""}

        # 3. 都沒有，就是 3 星寶石
        gem = random.choice(self.gems)
        return {"rarity": 3, "name": f"{gem['name_zh']}（{gem['name_en']}）", "title": "寶石",
                "quote": "", "pity": "", "result": ""}


class StandardBanner(Banner):
    key = "standard"
    name = "常駐池"

    def pick_five_star(self, player):
        return random.choice(self.standard_five), ""


class LimitedBanner(Banner):
    key = "limited"
    name = "限定池"

    def pick_five_star(self, player):
        # 大保底：上次歪了，這次一定是限定
        if player.guaranteed or random.random() < settings.LIMITED_CHANCE:
            result = "大保底" if player.guaranteed else "中了"
            player.guaranteed = False
            return random.choice(self.limited), result
        # 歪了：給常駐 5 星，下次必中
        player.guaranteed = True
        return random.choice(self.standard_five), "歪了"
