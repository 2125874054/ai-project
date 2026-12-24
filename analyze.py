# -*- coding: utf-8 -*-
"""读取 scores.csv（宽表：行是模型，列是测试项目），计算总分与分类均值，生成图表与 分析结果.md。"""
import os
import csv
import json
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

BASE = os.path.dirname(os.path.abspath(__file__))
SCORES = os.path.join(BASE, "scores.csv")
TASKS = os.path.join(BASE, "tasks.csv")
CHART_DIR = os.path.join(BASE, "charts")
os.makedirs(CHART_DIR, exist_ok=True)

PRODUCTS = ["豆包", "Kimi", "DeepSeek", "通义千问", "腾讯元宝"]
CATEGORIES = ["写作改写", "知识问答", "资料检索", "代码与数学", "长文本处理", "多轮与指令遵循"]
COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3"]

for fp in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False


def load_tasks():
    with open(TASKS, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_scores():
    """读取宽表评分表：第一行大分类（按组填在首列，其余留空），第二行测试项目，第三行起为模型。"""
    with open(SCORES, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    cat_row = rows[0][1:]
    item_row = rows[1][1:]
    cats = []
    current = None
    for c in cat_row:
        if c.strip():
            current = c.strip()
        cats.append(current)
    records = []
    models = []
    for row in rows[2:]:
        if not row or not row[0].strip():
            continue
        model = row[0].strip()
        models.append(model)
        for cat, item, val in zip(cats, item_row, row[1:]):
            records.append((model, cat, item, float(val)))
    return models, records


tasks = load_tasks()
models, records = load_scores()

overall = defaultdict(list)
by_cat = defaultdict(lambda: defaultdict(list))
for model, cat, item, score in records:
    overall[model].append(score)
    by_cat[cat][model].append(score)

order = sorted(PRODUCTS, key=lambda p: -sum(overall[p]) / len(overall[p]))
overall_mean = {p: sum(overall[p]) / len(overall[p]) for p in PRODUCTS}
cat_mean = {c: {p: sum(by_cat[c][p]) / len(by_cat[c][p]) for p in PRODUCTS} for c in CATEGORIES}

# 图 1 总分排序
fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=160)
vals = [overall_mean[p] for p in order][::-1]
names = order[::-1]
bars = ax.barh(names, vals, color="#4C72B0")
for b, v in zip(bars, vals):
    ax.text(b.get_width() + 0.03, b.get_y() + b.get_height() / 2, "%.2f" % v, va="center", fontsize=9)
ax.set_xlim(0, 5)
ax.set_xlabel("六类任务总均分（满分 5 分）")
ax.set_title("五款国产大模型产品总均分对比")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(CHART_DIR, "overall.png"))
plt.close(fig)

# 图 2 分类分组柱状
fig, ax = plt.subplots(figsize=(10.5, 4.2), dpi=160)
n = len(PRODUCTS)
width = 0.15
xs = list(range(len(CATEGORIES)))
for i, p in enumerate(PRODUCTS):
    vals = [cat_mean[c][p] for c in CATEGORIES]
    off = (i - (n - 1) / 2) * width
    ax.bar([x + off for x in xs], vals, width, label=p, color=COLORS[i])
ax.set_xticks(xs)
ax.set_xticklabels(CATEGORIES)
ax.set_ylim(0, 5)
ax.set_ylabel("均分")
ax.set_title("六类任务分项均分")
ax.legend(ncol=5, fontsize=8, loc="lower center", bbox_to_anchor=(0.5, 1.0))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(CHART_DIR, "category.png"))
plt.close(fig)

# 图 3 热力图
fig, ax = plt.subplots(figsize=(7.6, 3.4), dpi=160)
data = [[cat_mean[c][p] for c in CATEGORIES] for p in PRODUCTS]
im = ax.imshow(data, cmap="YlOrRd", vmin=3.0, vmax=5.0, aspect="auto")
ax.set_xticks(range(len(CATEGORIES)))
ax.set_xticklabels(CATEGORIES, fontsize=9)
ax.set_yticks(range(len(PRODUCTS)))
ax.set_yticklabels(PRODUCTS, fontsize=9)
for i in range(len(PRODUCTS)):
    for j in range(len(CATEGORIES)):
        ax.text(j, i, "%.1f" % data[i][j], ha="center", va="center", fontsize=8)
ax.set_title("产品与任务类别得分热力图")
fig.colorbar(im, ax=ax, shrink=0.8, label="均分")
fig.tight_layout()
fig.savefig(os.path.join(CHART_DIR, "heatmap.png"))
plt.close(fig)

# 分析结果.md
lines = []
lines.append("五款国产大模型产品横评数据结果")
lines.append("")
lines.append("数据来源：scores.csv（第一行是大分类，第二行是测试项目，第三行起是模型），评分口径为 1 至 5 分，共 30 条任务、5 款产品、150 条评分记录。")
lines.append("")
lines.append("一、总体排名")
for i, p in enumerate(order, 1):
    lines.append("%d. %s：%.2f 分" % (i, p, overall_mean[p]))
lines.append("")
lines.append("二、分项均分")
for c in CATEGORIES:
    ranking = sorted(PRODUCTS, key=lambda p: -cat_mean[c][p])
    text = "，".join("%s %.1f 分" % (p, cat_mean[c][p]) for p in ranking)
    lines.append("%s：%s" % (c, text))
lines.append("")
lines.append("三、领先项与落后项")
for p in PRODUCTS:
    best = max(CATEGORIES, key=lambda c: cat_mean[c][p])
    worst = min(CATEGORIES, key=lambda c: cat_mean[c][p])
    lines.append("%s：最强 %s（%.1f 分），最弱 %s（%.1f 分）" % (p, best, cat_mean[best][p], worst, cat_mean[worst][p]))
lines.append("")
lines.append("四、图表文件")
lines.append("charts/overall.png  总均分横向条形图")
lines.append("charts/category.png  六类任务分组柱状图")
lines.append("charts/heatmap.png  产品与类别得分热力图")
with open(os.path.join(BASE, "分析结果.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

with open(os.path.join(BASE, "analyze_summary.json"), "w", encoding="utf-8") as f:
    json.dump({
        "overall": {p: round(overall_mean[p], 2) for p in PRODUCTS},
        "order": order,
        "category": {c: {p: round(cat_mean[c][p], 2) for p in PRODUCTS} for c in CATEGORIES},
    }, f, ensure_ascii=False, indent=2)
print("done", {p: round(overall_mean[p], 2) for p in order})
