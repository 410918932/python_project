"""
tools/convert_gems.py：把公開素材（JSON）整理成遊戲用的 CSV

素材來源：Corpora（Darius Kazemi 整理的公開文字資料庫），CC0 授權
https://github.com/dariusk/corpora  →  data/materials/gemstones.json

原始清單有 350 種寶石礦物，太多也太冷門，
這裡只挑常見的幾種，加上我自己翻的中文名，存成 data/gems_3star.csv。
執行方式（在 python-final 資料夾裡）：python tools/convert_gems.py
"""

import csv
import json

# 我挑的寶石 → 中文名（翻譯是自己加的）
CHINESE_NAMES = {
    "agate": "瑪瑙", "amber": "琥珀", "amethyst": "紫水晶", "aquamarine": "海藍寶",
    "citrine": "黃水晶", "coral": "珊瑚", "garnet": "石榴石", "jade": "玉",
    "jasper": "碧玉", "lapis lazuli": "青金石", "malachite": "孔雀石",
    "moonstone": "月光石", "obsidian": "黑曜石", "onyx": "縞瑪瑙", "opal": "蛋白石",
    "pearl": "珍珠", "peridot": "橄欖石", "quartz": "石英", "spinel": "尖晶石",
    "sunstone": "日光石", "tanzanite": "坦桑石", "topaz": "托帕石",
    "tourmaline": "碧璽", "turquoise": "綠松石", "zircon": "鋯石",
}

SOURCE = "data/source/corpora_gemstones.json"
OUTPUT = "data/gems_3star.csv"


def main():
    try:
        with open(SOURCE, encoding="utf-8") as f:
            all_gems = json.load(f)["gemstones"]      # 一個英文名稱的 list
    except FileNotFoundError:
        print(f"找不到 {SOURCE}，請確認是在 python-final 資料夾裡執行。")
        return

    rows = []
    for name in all_gems:
        if name in CHINESE_NAMES:                     # 只留我挑的那幾種
            rows.append({"name_en": name.title(), "name_zh": CHINESE_NAMES[name]})

    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name_en", "name_zh"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"原始清單 {len(all_gems)} 種，挑出 {len(rows)} 種，存到 {OUTPUT}")


if __name__ == "__main__":
    main()
