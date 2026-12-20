"""
settings.py：遊戲的所有設定都放這裡，想調整數字只要改這個檔案
（機率是自己設定的假設值，不是任何遊戲的官方數據）
"""

GAME_TITLE = "保底抽卡小遊戲"

# ---- 鑽石 ----
START_GEMS = 16000        # 第一次玩時給的鑽石（剛好 100 抽）
COST_PER_PULL = 160       # 一抽要多少鑽石
SUPPLY_GEMS = 1600        # 「領取補給」一次給多少（測試、上台展示用）

# ---- 5 星機率與保底 ----
FIVE_STAR_RATE = 0.006    # 基礎機率 0.6%
SOFT_PITY_START = 74      # 第 74 抽開始，5 星機率逐抽上升（軟保底）
SOFT_PITY_STEP = 0.06     # 每多一抽加 6%
HARD_PITY = 90            # 第 90 抽必出 5 星（硬保底）
LIMITED_CHANCE = 0.5      # 限定池出 5 星時，50% 是限定角色；歪了下次必中

# ---- 4 星機率與保底 ----
FOUR_STAR_RATE = 0.051    # 4 星機率 5.1%
FOUR_STAR_PITY = 10       # 每 10 抽至少一個 4 星

# ---- 檔案位置 ----
CHARACTERS_FILE = "data/characters.csv"
GEMS_FILE = "data/gems_3star.csv"
SAVE_DIR = "save"
PLAYER_FILE = "save/player.csv"
HISTORY_FILE = "save/history.csv"
