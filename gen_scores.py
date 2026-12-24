# -*- coding: utf-8 -*-
"""生成初评示例评分表 scores.csv（宽表：行是模型，列是测试项目）。"""
import csv
import os

BASE = os.path.dirname(os.path.abspath(__file__))
TASKS = os.path.join(BASE, "tasks.csv")
OUT = os.path.join(BASE, "scores.csv")

# 各产品各六类任务的五条任务合计分（初评示例数据）
SUMS = {
    "豆包":     {"写作改写": 23, "知识问答": 20, "资料检索": 19, "代码与数学": 18, "长文本处理": 20, "多轮与指令遵循": 23},
    "Kimi":     {"写作改写": 21, "知识问答": 21, "资料检索": 23, "代码与数学": 19, "长文本处理": 23, "多轮与指令遵循": 20},
    "DeepSeek": {"写作改写": 22, "知识问答": 23, "资料检索": 19, "代码与数学": 24, "长文本处理": 23, "多轮与指令遵循": 22},
    "通义千问": {"写作改写": 21, "知识问答": 22, "资料检索": 22, "代码与数学": 21, "长文本处理": 21, "多轮与指令遵循": 21},
    "腾讯元宝": {"写作改写": 19, "知识问答": 19, "资料检索": 21, "代码与数学": 17, "长文本处理": 18, "多轮与指令遵循": 19},
}
PRODUCTS = ["豆包", "Kimi", "DeepSeek", "通义千问", "腾讯元宝"]


def load_tasks():
    with open(TASKS, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    last_cat = None
    for r in rows:
        if r.get("category", "").strip():
            last_cat = r["category"].strip()
        r["category"] = last_cat
    return rows


def build_matrix(tasks):
    by_cat = {}
    for t in tasks:
        by_cat.setdefault(t["category"], []).append(t["id"])
    matrix = {}
    for p_idx, product in enumerate(PRODUCTS):
        scores = {}
        for c_idx, (cat, total) in enumerate(SUMS[product].items()):
            ids = by_cat[cat]
            base = total // 5
            rem = total - base * 5
            arr = [base + 1] * rem + [base] * (5 - rem)
            # 轮换高分位置，避免同产品六类都落在同一顺序上
            shift = (p_idx + c_idx) % 5
            arr = arr[shift:] + arr[:shift]
            for tid, sc in zip(ids, arr):
                scores[tid] = sc
        matrix[product] = scores
    return matrix


def item_label(t):
    """测试项目表头：编号加项目名，例如 W1 通知改写。"""
    tid = t.get("id", "").strip()
    name = t.get("name", "").strip()
    return (tid + " " + name).strip()


def main():
    tasks = load_tasks()
    matrix = build_matrix(tasks)
    cat_row = ["模型名称"]
    item_row = [""]
    last_cat = None
    for t in tasks:
        if t["category"] != last_cat:
            cat_row.append(t["category"])
            last_cat = t["category"]
        else:
            cat_row.append("")
        item_row.append(item_label(t))
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(cat_row)
        w.writerow(item_row)
        for p in PRODUCTS:
            w.writerow([p] + [matrix[p][t["id"]] for t in tasks])
    print("models", len(PRODUCTS), "tasks", len(tasks))


if __name__ == "__main__":
    main()
