import os
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager

folder = Path(__file__).resolve().parents[2] / "output/tables/zhou"
dst = folder.parents[1] / "figures"
dst.mkdir(parents=True, exist_ok=True)

if os.environ.get("CJK_FONT"):
    font_manager.fontManager.addfont(os.environ["CJK_FONT"])
families = {font.name for font in font_manager.fontManager.ttflist}
cjk = next(
    (
        k
        for k in (
            "Noto Sans CJK SC",
            "Source Han Sans SC",
            "Microsoft YaHei",
            "PingFang SC",
            "SimHei",
        )
        if k in families
    ),
    None,
)
if os.environ.get("CJK_FONT"):
    cjk = font_manager.FontProperties(fname=os.environ["CJK_FONT"]).get_name()
if not cjk:
    raise RuntimeError("Set CJK_FONT to a Chinese font .otf or .ttf file")
plt.rcParams.update(
    {
        "font.family": cjk,
        "font.size": 11,
        "axes.unicode_minus": False,
        "text.color": "#18384A",
        "axes.labelcolor": "#18384A",
        "xtick.color": "#18384A",
        "ytick.color": "#18384A",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
    }
)
a = pd.read_csv(folder / "ui_counts.csv")
fig, ax = plt.subplots(figsize=(7.5, 2.06))
fig.subplots_adjust(top=0.94, bottom=0.18, left=0.05, right=0.99)
ax.bar(a.score, a.n, width=0.35, color=["#738998"] * 4 + ["#D19447"] + ["#187A75"] * 4)
for i, v in zip(a.score, a.n):
    ax.text(i, v + 0.7, str(v), ha="center", va="bottom", fontsize=11)
ax.set(
    xticks=a.score,
    xticklabels=[f"{v:g}分" for v in a.score],
    yticks=[0, 20, 40],
    ylim=(0, 56),
    xlim=(0.7, 5.3),
)
ax.yaxis.grid(True, color="#DBE5EA", lw=0.7)
ax.set_axisbelow(True)
fig.savefig(dst / "ui_distribution.png", dpi=300)
plt.close(fig)
g = pd.read_csv(folder / "group_descriptives.csv")
from scipy.stats import t

fig, ax = plt.subplots(figsize=(7.5, 2.68))
fig.subplots_adjust(top=0.81, bottom=0.16, left=0.27, right=0.96)
for k, off, name, color, shape in [
    ("all", 0.12, "全部受访者", "#0C7470", "o"),
    ("unflagged", -0.12, "未标记受访者", "#AF6522", "D"),
]:
    u = g[(g["sample"] == k) & (g.group == "living")].sort_values("code")
    y = np.arange(4)[::-1] + off
    err = t.ppf(0.975, u.n - 1) * u.sd / (u.n**0.5)
    ax.errorbar(
        u["mean"], y, xerr=err, fmt=shape, markersize=6, capsize=3, color=color, label=name, lw=1.6
    )
ax.set(
    yticks=np.arange(4)[::-1],
    yticklabels=["独居", "仅与配偶同住", "仅与子女同住", "与配偶和子女同住"],
    xticks=np.arange(2.5, 4.51, 0.5),
    xlim=(2.3, 4.6),
    ylim=(-0.42, 3.42),
)
ax.xaxis.grid(True, color="#DBE5EA", lw=0.7)
ax.set_axisbelow(True)
ax.legend(loc="lower center", bbox_to_anchor=(0.43, 1.01), ncol=2, frameon=False, fontsize=11)
fig.savefig(dst / "living_ci.png", dpi=300)
plt.close(fig)
g = pd.read_csv(folder / "regression_recheck.csv")
fig, ax = plt.subplots(figsize=(7.5, 2.9))
fig.subplots_adjust(top=0.84, bottom=0.15, left=0.235, right=0.97)
ax.axvline(0, color="#66788A", ls="--", lw=1.0)
for k, off, name, color, shape in [
    ("all_raw", 0.14, "200 人", "#0C7470", "o"),
    ("unflagged_raw", -0.14, "177 人", "#AF6522", "D"),
]:
    u = g[g.model == k].set_index("variable").loc[["pu", "pv", "peou", "pr", "its"]]
    y = np.arange(5)[::-1] + off
    ax.errorbar(
        u.B,
        y,
        xerr=[u.B - u.CI_low, u.CI_high - u.B],
        fmt=shape,
        markersize=6,
        capsize=3,
        color=color,
        label=name,
        lw=1.6,
    )
ax.set(
    yticks=np.arange(5)[::-1],
    yticklabels=["感知有用性", "感知价值", "感知易用性", "PR 原得分", "代际技术支持"],
    xticks=np.arange(-0.2, 0.61, 0.1),
    xlim=(-0.23, 0.63),
    ylim=(-0.45, 4.45),
)
ax.xaxis.grid(True, color="#DBE5EA", lw=0.65)
ax.set_axisbelow(True)
ax.legend(loc="lower center", bbox_to_anchor=(0.42, 1.0), ncol=2, frameon=False, fontsize=11)
fig.savefig(dst / "regression_ci.png", dpi=300)
plt.close(fig)
