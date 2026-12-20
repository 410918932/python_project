"""
analyze.py：讀取模擬結果，用 Pandas 做統計、用 matplotlib 畫圖
"""

import logging
import os

import matplotlib
matplotlib.use("Agg")                # 不開視窗，直接存成圖片檔
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config
from gacha import build_pools

# 中文字型：Windows 用微軟正黑體，其他系統會往後找
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC",
                                   "WenQuanYi Zen Hei", "PingFang TC", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False     # 負號正常顯示
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # 隱藏找字型的警告訊息

# 四種卡池固定用同一組顏色（藍、橘、綠、黃）
COLORS = {
    "無保底": "#257de0",
    "硬保底": "#f47230",
    "軟保底": "#00b894",
    "軟保底＋50/50": "#f2a600",
}
POOL_ORDER = list(COLORS.keys())
TEXT_GRAY = "#666666"


def load_results(cfg=config):
    """讀取模擬結果 CSV；檔案不存在時給清楚的提示。"""
    path = os.path.join(cfg.RESULTS_DIR, "simulation_results.csv")
    try:
        return pd.read_csv(path)
    except FileNotFoundError:
        print(f"找不到 {path}，請先執行 simulate.py（或 main.py）產生模擬資料。")
        raise


def make_summary(df, cfg=config):
    """每種卡池的統計表：平均、中位數、標準差、分位數、理論值。"""
    grouped = df.groupby("pool")["pulls"]
    summary = pd.DataFrame({
        "平均抽數": grouped.mean(),
        "中位數": grouped.median(),
        "標準差": grouped.std(),
        "最少": grouped.min(),
        "90%玩家在幾抽內拿到": grouped.quantile(0.90),
        "99%玩家在幾抽內拿到": grouped.quantile(0.99),
        "最多": grouped.max(),
        "歪過的比例": df.groupby("pool")["lost_fifty_fifty"].mean(),
    })

    # 理論平均值（公式算出來的），跟模擬結果對照
    theory = {p.name: p.expected_limited_pulls(cfg.LIMITED_CHANCE) for p in build_pools(cfg)}
    summary["理論平均"] = pd.Series(theory)
    summary["誤差%"] = (summary["平均抽數"] - summary["理論平均"]) / summary["理論平均"] * 100

    return summary.reindex(POOL_ORDER).round(2)


def make_budget_table(df, budgets=(50, 90, 120, 160, 180)):
    """存 N 抽的話，有多少比例的玩家能拿到限定角色？"""
    rows = {}
    for pool in POOL_ORDER:
        pulls = df.loc[df["pool"] == pool, "pulls"]
        rows[pool] = {f"{b}抽內": round((pulls <= b).mean() * 100, 1) for b in budgets}
    return pd.DataFrame(rows).T          # 每列是一種卡池，數字是百分比


def _style(ax):
    """把圖表的框線、格線調淡，讓資料本身最明顯。"""
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#cccccc")
    ax.tick_params(colors=TEXT_GRAY)
    ax.grid(axis="y", color="#eeeeee")
    ax.set_axisbelow(True)


def plot_rate_curve(path, cfg=config):
    """圖 1：每種機制下，第 k 抽出 5 星的機率（三張小圖上下排）。"""
    k = np.arange(1, cfg.HARD_PITY + 1)
    pools = build_pools(cfg)[:3]              # 50/50 的機率曲線跟軟保底一樣，不重複畫
    fig, axes = plt.subplots(3, 1, figsize=(8, 7), sharex=True, sharey=True)
    for ax, pool in zip(axes, pools):
        rate = pool.five_star_rate(k) * 100
        ax.step(k, rate, where="mid", color=COLORS[pool.name], linewidth=2)
        ax.set_yscale("log")
        ax.set_ylim(0.3, 150)
        ax.set_yticks([0.6, 10, 100], ["0.6%", "10%", "100%"])
        ax.set_title(pool.name, loc="left", fontsize=11)
        _style(ax)
    axes[1].annotate(f"第 {cfg.HARD_PITY} 抽必出", xy=(cfg.HARD_PITY, 100), xytext=(62, 25),
                     color=TEXT_GRAY, arrowprops=dict(arrowstyle="->", color=TEXT_GRAY))
    axes[2].annotate(f"第 {cfg.SOFT_PITY_START} 抽起每抽 +{cfg.SOFT_PITY_STEP:.0%}",
                     xy=(cfg.SOFT_PITY_START, 6.6), xytext=(38, 25),
                     color=TEXT_GRAY, arrowprops=dict(arrowstyle="->", color=TEXT_GRAY))
    axes[-1].set_xlabel("距離上一隻 5 星的第幾抽")
    axes[1].set_ylabel("這一抽出 5 星的機率（對數刻度）")
    fig.suptitle("三種機制的 5 星機率")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_distributions(df, path):
    """圖 2：四種卡池「要幾抽才拿到限定」的分布（2×2 小圖）。"""
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True)
    bins = np.arange(0, 401, 5)
    for ax, pool in zip(axes.flat, POOL_ORDER):
        pulls = df.loc[df["pool"] == pool, "pulls"]
        ax.hist(pulls.clip(upper=400), bins=bins, color=COLORS[pool], edgecolor="white", linewidth=0.5)
        ax.axvline(pulls.mean(), color="#191919", linestyle="--", linewidth=1)
        ax.set_title(f"{pool}　平均 {pulls.mean():.1f} 抽", fontsize=11)
        _style(ax)
    for ax in axes[1]:
        ax.set_xlabel("拿到限定角色花的抽數（超過 400 抽併在最右邊）")
    for ax in axes[:, 0]:
        ax.set_ylabel("玩家人數")
    fig.suptitle("每種卡池要幾抽才拿到限定角色（各模擬 10 萬位玩家，虛線為平均）")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_cdf(df, path):
    """圖 3：抽了 N 抽時，已經拿到限定角色的玩家比例（累積機率）。"""
    x = np.arange(0, 401)
    fig, ax = plt.subplots(figsize=(9, 5))
    for pool in POOL_ORDER:
        pulls = np.sort(df.loc[df["pool"] == pool, "pulls"].to_numpy())
        y = np.searchsorted(pulls, x, side="right") / len(pulls) * 100
        ax.plot(x, y, color=COLORS[pool], linewidth=2, label=pool)
    ax.axhline(90, color="#bbbbbb", linestyle=":", linewidth=1)
    ax.text(2, 91.5, "90% 玩家", color=TEXT_GRAY, fontsize=9)
    ax.set_xlim(0, 400)
    ax.set_ylim(0, 102)
    ax.set_xlabel("已經抽了幾抽")
    ax.set_ylabel("已拿到限定角色的玩家比例（%）")
    ax.set_title("存幾抽才夠？累積機率曲線")
    _style(ax)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_mean_median(summary, path):
    """圖 4：四種卡池的平均抽數與中位數。"""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    x = np.arange(len(POOL_ORDER))
    means = summary.loc[POOL_ORDER, "平均抽數"]
    medians = summary.loc[POOL_ORDER, "中位數"]
    colors = [COLORS[p] for p in POOL_ORDER]
    ax.bar(x - 0.2, means, width=0.38, color=colors, label="平均")
    ax.bar(x + 0.2, medians, width=0.38, color=colors, alpha=0.45, hatch="//",
           edgecolor="white", label="中位數")
    for i in range(len(x)):
        ax.text(x[i] - 0.2, means.iloc[i] + 2, f"{means.iloc[i]:.0f}", ha="center", color="#191919")
        ax.text(x[i] + 0.2, medians.iloc[i] + 2, f"{medians.iloc[i]:.0f}", ha="center", color="#191919")
    ax.set_xticks(x, POOL_ORDER)
    ax.set_ylabel("抽數")
    ax.set_title("平均（實心）與中位數（斜線）")
    _style(ax)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_fifty_fifty(df, path):
    """圖 5：50/50 卡池裡，「沒歪」和「歪過」的玩家各要幾抽。"""
    data = df[df["pool"] == "軟保底＋50/50"]
    won = data.loc[~data["lost_fifty_fifty"], "pulls"]
    lost = data.loc[data["lost_fifty_fifty"], "pulls"]
    bins = np.arange(0, 186, 3)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    # stacked=True：兩群疊起來畫，加起來就是全部玩家
    ax.hist([won, lost], bins=bins, stacked=True, color=["#257de0", "#f47230"],
            edgecolor="white", linewidth=0.5,
            label=[f"一次就中（{len(won) / len(data):.0%}，平均 {won.mean():.0f} 抽）",
                   f"歪過一次（{len(lost) / len(data):.0%}，平均 {lost.mean():.0f} 抽）"])
    ax.set_xlabel("拿到限定角色花的抽數")
    ax.set_ylabel("玩家人數")
    ax.set_title("軟保底＋50/50：運氣好壞會分成兩群")
    _style(ax)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def run_analysis(cfg=config):
    """讀資料 → 統計 → 存表格 → 畫五張圖。"""
    df = load_results(cfg)
    os.makedirs(cfg.RESULTS_DIR, exist_ok=True)
    os.makedirs(cfg.CHARTS_DIR, exist_ok=True)

    summary = make_summary(df, cfg)
    budget = make_budget_table(df)
    summary.to_csv(os.path.join(cfg.RESULTS_DIR, "summary.csv"), encoding="utf-8-sig")
    budget.to_csv(os.path.join(cfg.RESULTS_DIR, "budget_probability.csv"), encoding="utf-8-sig")

    plot_rate_curve(os.path.join(cfg.CHARTS_DIR, "1_rate_curve.png"), cfg)
    plot_distributions(df, os.path.join(cfg.CHARTS_DIR, "2_distributions.png"))
    plot_cdf(df, os.path.join(cfg.CHARTS_DIR, "3_cdf.png"))
    plot_mean_median(summary, os.path.join(cfg.CHARTS_DIR, "4_mean_median.png"))
    plot_fifty_fifty(df, os.path.join(cfg.CHARTS_DIR, "5_fifty_fifty.png"))

    pd.set_option("display.width", 200)
    pd.set_option("display.unicode.east_asian_width", True)
    print("\n=== 各卡池統計 ===")
    print(summary)
    print("\n=== 存 N 抽能拿到限定角色的玩家比例（%）===")
    print(budget)
    print(f"\n表格存在 {cfg.RESULTS_DIR}/，圖表存在 {cfg.CHARTS_DIR}/")
    return summary, budget


if __name__ == "__main__":
    run_analysis()
