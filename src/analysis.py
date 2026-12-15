"""Summary calculations, NumPy exploration, and Matplotlib charts."""

from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from load_data import ROOT, load_rows


MONTHS_RU = ["Янв", "Фев", "Мар", "Апр", "Май", "Июн", "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек"]


def sum_by(rows, key, value="Sales"):
    totals = defaultdict(float)
    for row in rows:
        totals[row[key]] += row[value]
    return dict(totals)


def mean(values):
    return sum(values) / len(values) if values else 0.0


def monthly_sales(rows):
    totals = defaultdict(float)
    for row in rows:
        totals[(row["Order Date"].year, row["Order Date"].month)] += row["Sales"]
    return dict(sorted(totals.items()))


def calculate(rows):
    sales = [row["Sales"] for row in rows]
    total_sales = sum(sales)
    total_profit = sum(row["Profit"] for row in rows)
    category_sales = sum_by(rows, "Category")
    region_sales = sum_by(rows, "Region")
    monthly = monthly_sales(rows)
    best_category = max(category_sales, key=category_sales.get)
    peak_month = max(monthly, key=monthly.get)
    return {
        "rows": len(rows), "sales": total_sales, "profit": total_profit,
        "category_sales": category_sales, "region_sales": region_sales,
        "monthly": monthly, "best_category": best_category,
        "peak_month": peak_month, "profit_margin": total_profit / total_sales,
        "avg_line_margin": mean([row["Profit"] / row["Sales"] for row in rows if row["Sales"] != 0]),
        "avg_line_sales": mean(sales),
    }


def format_money(value):
    return f"${value:,.2f}"


def save_answers(result):
    month_year, month = result["peak_month"]
    lines = [
        f"Строк в файле: {result['rows']}",
        f"Общая выручка: {format_money(result['sales'])}",
        f"Общая прибыль: {format_money(result['profit'])}",
        f"Категория с самой большой выручкой: {result['best_category']} ({format_money(result['category_sales'][result['best_category']])})",
        f"Максимум выручки за месяц: {MONTHS_RU[month - 1]} {month_year} ({format_money(result['monthly'][(month_year, month)])})",
        f"Продажи West: {format_money(result['region_sales']['West'])}; East: {format_money(result['region_sales']['East'])}",
        f"Средняя выручка на строку заказа: {format_money(result['avg_line_sales'])}",
        f"Среднее расчётное отношение прибыли к продажам по строкам: {result['avg_line_margin']:.2%}",
        f"Общая рентабельность (общая прибыль / общая выручка): {result['profit_margin']:.2%}",
        "Выручка по месяцам:",
    ]
    lines.extend(
        f"{year}-{month:02d}: {format_money(value)}"
        for (year, month), value in result["monthly"].items()
    )
    out = ROOT / "results" / "answers.txt"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return lines


def numpy_summary(rows):
    values = np.array([row["Sales"] for row in rows], dtype=float)
    table = np.array([[row["Sales"], row["Quantity"]] for row in rows], dtype=float)
    above_average = values[values > values.mean()]
    return values, table, above_average


def create_charts(rows, result):
    charts = ROOT / "charts"
    charts.mkdir(exist_ok=True)
    monthly = result["monthly"]
    labels = [f"{MONTHS_RU[m - 1]} {y}" for y, m in monthly]
    values = list(monthly.values())
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(labels, values, marker="o", linewidth=2, color="#247BA0")
    ax.set(title="Выручка по месяцам", xlabel="Месяц", ylabel="Выручка, $")
    ax.tick_params(axis="x", labelrotation=60)
    ax.grid(axis="y", alpha=.25)
    fig.tight_layout(); fig.savefig(charts / "monthly_sales.png", dpi=160, bbox_inches="tight"); plt.close(fig)

    cats = list(result["category_sales"])
    cat_values = [result["category_sales"][cat] for cat in cats]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(cats, cat_values, color=["#70C1B3", "#F3A712", "#247BA0"])
    ax.set(title="Выручка по категориям", xlabel="Категория", ylabel="Выручка, $")
    ax.set_ylim(bottom=0); ax.grid(axis="y", alpha=.25)
    fig.tight_layout(); fig.savefig(charts / "category_sales.png", dpi=160, bbox_inches="tight"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist([row["Sales"] for row in rows], bins=40, color="#F3A712", edgecolor="white")
    ax.set(title="Распределение сумм строк заказа", xlabel="Продажи, $", ylabel="Число строк")
    fig.tight_layout(); fig.savefig(charts / "sales_distribution.png", dpi=160, bbox_inches="tight"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter([row["Quantity"] for row in rows], [row["Sales"] for row in rows], alpha=.3, s=14, color="#247BA0")
    ax.set(title="Количество товара и продажи", xlabel="Количество единиц", ylabel="Продажи, $")
    fig.tight_layout(); fig.savefig(charts / "quantity_vs_sales.png", dpi=160, bbox_inches="tight"); plt.close(fig)


def main():
    rows = load_rows()
    result = calculate(rows)
    lines = save_answers(result)
    values, table, above_average = numpy_summary(rows)
    print("\n".join(lines))
    print(f"\nNumPy: shape={values.shape}; mean={values.mean():.2f}; max={values.max():.2f}; выше среднего={len(above_average)}")
    print(f"Таблица Sales/Quantity: shape={table.shape}; первые 3 строки:\n{table[:3, :2]}")
    create_charts(rows, result)
    print("Графики сохранены в charts/.")


if __name__ == "__main__":
    main()
