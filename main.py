"""
main.py：保底抽卡小遊戲（在終端機裡玩）
執行：在 PyCharm 打開這個檔案按執行，或在終端機輸入 python main.py
"""

import csv
import time

import settings
from banner import LimitedBanner, StandardBanner
from player import Player
from stats import show_stats


def load_csv(path):
    """讀 CSV 成 list of dict；檔案不見時給清楚的提示。"""
    try:
        with open(path, encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        print(f"找不到素材檔 {path}，請確認是在 python-final 資料夾裡執行。")
        raise


def five_star_effect():
    """抽到 5 星時的文字特效：一排一排星星閃出來。"""
    for width in (5, 15, 30, 15, 5):
        print(("★" * width).center(40))
        time.sleep(0.15)


def show_item(item):
    """印出一個抽卡結果。"""
    stars = "★" * item["rarity"]
    if item["rarity"] == 5:
        five_star_effect()
        print(f"  {stars} 【{item['title']}】{item['name']}")
        print(f"     {item['quote']}")
        if item["result"]:
            print(f"     （第 {item['pity']} 抽出貨，50/50：{item['result']}）")
    elif item["rarity"] == 4:
        print(f"  {stars}   【{item['title']}】{item['name']}　{item['quote']}")
    else:
        print(f"  {stars}    {item['name']}")


def do_pull(player, banner, times):
    """抽 times 次（1 或 10）。"""
    if not player.can_afford(times):
        need = settings.COST_PER_PULL * times
        print(f"鑽石不夠喔！需要 {need}，你只有 {player.gems}。可以選「領取補給」。")
        return

    player.gems -= settings.COST_PER_PULL * times
    results = []
    for _ in range(times):
        item = banner.pull(player)
        player.record(banner, item)
        results.append(item)

    if times > 1 and any(r["rarity"] == 5 for r in results):
        print("\n✨ 金光閃閃！這次十連有 5 星！✨")
    print()
    for item in results:
        show_item(item)


def show_bag(player):
    bag = player.bag()
    if not bag:
        print("背包是空的，先去抽卡吧！")
        return
    print("\n【背包】")
    # 依星級高到低排序
    for (rarity, name), n in sorted(bag.items(), key=lambda x: (-x[0][0], x[0][1])):
        print(f"  {'★' * rarity:<5} {name} × {n}")


def show_header(player, banner):
    counter = player.pity[banner.key]
    print("\n" + "=" * 40)
    print(f"  {settings.GAME_TITLE}　｜　鑽石：{player.gems:,}")
    print(f"  目前卡池：{banner.name}")
    print(f"  距離 5 星保底還差 {settings.HARD_PITY - counter['five']} 抽", end="")
    if banner.key == "limited":
        print(f"　｜　大保底：{'有' if player.guaranteed else '沒有'}")
    else:
        print()
    print("=" * 40)
    print(f"  1. 單抽（{settings.COST_PER_PULL} 鑽）")
    print(f"  2. 十連（{settings.COST_PER_PULL * 10} 鑽）")
    print("  3. 切換卡池")
    print("  4. 背包")
    print("  5. 抽卡紀錄與統計")
    print(f"  6. 領取補給（+{settings.SUPPLY_GEMS} 鑽）")
    print("  0. 存檔離開")


def main():
    characters = load_csv(settings.CHARACTERS_FILE)
    gems = load_csv(settings.GEMS_FILE)
    banners = [LimitedBanner(characters, gems), StandardBanner(characters, gems)]
    current = 0                                  # 目前是第幾個卡池

    player, message = Player.load()
    print(message)
    print(f"本期限定：【{banners[0].limited[0]['title']}】{banners[0].limited[0]['name']}")

    while True:
        banner = banners[current]
        show_header(player, banner)
        try:
            choice = int(input("請選擇："))
        except ValueError:
            print("請輸入選單上的數字喔。")
            continue
        except (EOFError, KeyboardInterrupt):    # 直接關掉視窗或按 Ctrl+C
            choice = 0

        if choice == 1:
            do_pull(player, banner, 1)
        elif choice == 2:
            do_pull(player, banner, 10)
        elif choice == 3:
            current = (current + 1) % len(banners)
            print(f"已切換到 {banners[current].name}")
        elif choice == 4:
            show_bag(player)
        elif choice == 5:
            show_stats(player.history)
        elif choice == 6:
            player.gems += settings.SUPPLY_GEMS
            print(f"領到 {settings.SUPPLY_GEMS} 鑽石！")
        elif choice == 0:
            player.save()
            print("已存檔，下次見！")
            break
        else:
            print("沒有這個選項喔，請輸入 0～6。")


if __name__ == "__main__":
    main()
