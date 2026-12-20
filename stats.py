"""
stats.py：用 Pandas 分析「自己的」抽卡紀錄
"""

import pandas as pd

import settings

# 參考值：simulation_model 資料夾裡，用同樣規則模擬 10 萬位玩家算出的理論平均
THEORY_AVG_FIVE_STAR = 62.3      # 平均幾抽出一隻 5 星


def show_stats(history):
    """history：Player.history（list of dict）。印出統計結果。"""
    if not history:
        print("還沒有抽卡紀錄喔，先去抽幾次吧！")
        return

    df = pd.DataFrame(history)
    df["rarity"] = df["rarity"].astype(int)

    total = len(df)
    print(f"\n總共抽了 {total} 次，花了 {total * settings.COST_PER_PULL:,} 鑽石")

    # 1. 各星級數量與比例
    counts = df["rarity"].value_counts().sort_index(ascending=False)
    print("\n【各星級】")
    for rarity, n in counts.items():
        print(f"  {rarity} 星：{n:>4} 個（{n / total:.1%}）")

    # 2. 5 星紀錄
    five = df[df["rarity"] == 5].copy()
    if five.empty:
        print("\n還沒抽到 5 星，再加油！")
        return
    five["pity"] = five["pity"].astype(int)
    print("\n【5 星紀錄】")
    for _, row in five.iterrows():
        mark = f"（{row['result']}）" if row["result"] else ""
        print(f"  第 {row['no']} 抽：{row['name']}，花了 {row['pity']} 抽{mark}")

    avg = five["pity"].mean()
    print(f"\n平均 {avg:.1f} 抽出一隻 5 星（模擬 10 萬人的理論值約 {THEORY_AVG_FIVE_STAR} 抽）")

    # 3. 限定池的 50/50 戰績
    limited = five[five["banner"] == "限定池"]
    if not limited.empty:
        won = (limited["result"] == "中了").sum()
        lost = (limited["result"] == "歪了").sum()
        print(f"限定池 50/50：中了 {won} 次、歪了 {lost} 次")

    # 4. 各卡池分開看（groupby）
    print("\n【各卡池】")
    table = df.groupby("banner")["rarity"].agg(抽數="count", 五星數=lambda s: (s == 5).sum())
    print(table.to_string())
