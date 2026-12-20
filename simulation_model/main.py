"""
main.py：一鍵執行整個流程（模擬 → 存檔 → 統計 → 畫圖）
在 PyCharm 直接按執行，或在終端機輸入：python main.py
"""

import time

from simulate import run_simulation, save_results
from analyze import run_analysis


def main():
    start = time.time()
    df = run_simulation()
    save_results(df)
    run_analysis()
    print(f"\n全部完成，花了 {time.time() - start:.1f} 秒")


if __name__ == "__main__":
    main()
