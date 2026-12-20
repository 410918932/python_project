"""
player.py：玩家資料（鑽石、保底計數、抽卡紀錄），以及存檔／讀檔
"""

import csv
import os

import settings

HISTORY_FIELDS = ["no", "banner", "rarity", "name", "pity", "result"]


class Player:
    def __init__(self):
        self.gems = settings.START_GEMS
        # 每個卡池各自的保底計數（dict 裡面再放 dict）
        self.pity = {
            "limited": {"five": 0, "four": 0},
            "standard": {"five": 0, "four": 0},
        }
        self.guaranteed = False      # 限定池下一隻 5 星是否保證限定
        self.history = []            # 每抽一次就加一筆 dict

    # ---------- 抽卡相關 ----------
    def can_afford(self, times):
        return self.gems >= settings.COST_PER_PULL * times

    def record(self, banner, item):
        """把一次抽卡結果記到 history。"""
        self.history.append({
            "no": len(self.history) + 1,
            "banner": banner.name,
            "rarity": item["rarity"],
            "name": item["name"],
            "pity": item["pity"],
            "result": item["result"],
        })

    def bag(self):
        """背包：從抽卡紀錄數出每個角色／寶石各有幾個。回傳 dict。"""
        counts = {}
        for row in self.history:
            key = (int(row["rarity"]), row["name"])
            counts[key] = counts.get(key, 0) + 1
        return counts

    # ---------- 存檔 ----------
    def save(self):
        os.makedirs(settings.SAVE_DIR, exist_ok=True)

        # 玩家狀態：一行一個項目（key, value）
        with open(settings.PLAYER_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["key", "value"])
            writer.writerow(["gems", self.gems])
            writer.writerow(["limited_five", self.pity["limited"]["five"]])
            writer.writerow(["limited_four", self.pity["limited"]["four"]])
            writer.writerow(["standard_five", self.pity["standard"]["five"]])
            writer.writerow(["standard_four", self.pity["standard"]["four"]])
            writer.writerow(["guaranteed", int(self.guaranteed)])

        # 抽卡紀錄：一抽一行
        with open(settings.HISTORY_FILE, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=HISTORY_FIELDS)
            writer.writeheader()
            writer.writerows(self.history)

    # ---------- 讀檔 ----------
    @classmethod
    def load(cls):
        """有存檔就讀進來，沒有（或壞掉）就開新遊戲。回傳 (player, 訊息)。"""
        player = cls()
        try:
            with open(settings.PLAYER_FILE, encoding="utf-8") as f:
                data = {row["key"]: int(row["value"]) for row in csv.DictReader(f)}
            player.gems = data["gems"]
            player.pity["limited"] = {"five": data["limited_five"], "four": data["limited_four"]}
            player.pity["standard"] = {"five": data["standard_five"], "four": data["standard_four"]}
            player.guaranteed = bool(data["guaranteed"])

            with open(settings.HISTORY_FILE, encoding="utf-8-sig") as f:
                player.history = list(csv.DictReader(f))
            return player, f"讀取存檔成功，歡迎回來！你已經抽了 {len(player.history)} 次。"

        except FileNotFoundError:
            return cls(), "沒有找到存檔，開始新遊戲。"
        except (KeyError, ValueError):
            return cls(), "存檔格式不對，已經開始新遊戲（舊檔不會被刪掉，存檔時才會覆蓋）。"
