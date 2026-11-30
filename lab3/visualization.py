from pathlib import Path
from typing import Optional
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["grid.color"] = "#E0E0E0"
plt.rcParams["grid.linestyle"] = "--"
plt.rcParams["grid.alpha"] = 0.7


RISK_PALETTE = {
    "Good": "#2E7D32",
    "Bad": "#D32F2F",
    1: "#2E7D32",
    2: "#D32F2F"
}


def plot_numerical_distributions(df: pd.DataFrame, output_path: Path) -> Path:
    """
    Строит гистограммы с кривыми плотности распределения (KDE) для ключевых числовых признаков:
    суммы кредита, срока кредита и возраста.
    """
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))

    sns.histplot(df["credit_amount"], kde=True, ax=axes[0], color="#1976D2", bins=30, edgecolor="white")
    axes[0].axvline(df["credit_amount"].mean(), color="#D32F2F", linestyle="--", linewidth=1.8, label=f"Среднее: {df['credit_amount'].mean():.0f}")
    axes[0].axvline(df["credit_amount"].median(), color="#388E3C", linestyle="-", linewidth=1.8, label=f"Медиана: {df['credit_amount'].median():.0f}")
    axes[0].set_title("Распределение суммы кредита", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Сумма кредита (DM)")
    axes[0].set_ylabel("Частота")
    axes[0].legend()
    axes[0].grid(True)

    sns.histplot(df["duration_months"], kde=True, ax=axes[1], color="#7B1FA2", bins=25, edgecolor="white")
    axes[1].axvline(df["duration_months"].mean(), color="#D32F2F", linestyle="--", linewidth=1.8, label=f"Среднее: {df['duration_months'].mean():.1f}")
    axes[1].axvline(df["duration_months"].median(), color="#388E3C", linestyle="-", linewidth=1.8, label=f"Медиана: {df['duration_months'].median():.0f}")
    axes[1].set_title("Распределение срока кредита", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("Срок кредита (мес.)")
    axes[1].set_ylabel("Частота")
    axes[1].legend()
    axes[1].grid(True)

    sns.histplot(df["age"], kde=True, ax=axes[2], color="#F57C00", bins=25, edgecolor="white")
    axes[2].axvline(df["age"].mean(), color="#D32F2F", linestyle="--", linewidth=1.8, label=f"Среднее: {df['age'].mean():.1f}")
    axes[2].axvline(df["age"].median(), color="#388E3C", linestyle="-", linewidth=1.8, label=f"Медиана: {df['age'].median():.0f}")
    axes[2].set_title("Распределение возраста заемщиков", fontsize=11, fontweight="bold")
    axes[2].set_xlabel("Возраст (лет)")
    axes[2].set_ylabel("Частота")
    axes[2].legend()
    axes[2].grid(True)

    plt.tight_layout()
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    return output_path


def plot_boxplots_by_risk(df: pd.DataFrame, output_path: Path) -> Path:
    """
    Строит Boxplot-диаграммы («ящики с усами») для выявления выбросов
    и сравнения ключевых характеристик надежных и проблемных заемщиков.
    """
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    risk_col = "credit_risk_desc" if "credit_risk_desc" in df.columns else "credit_risk"

    sns.boxplot(
        data=df, x=risk_col, y="credit_amount", hue=risk_col, ax=axes[0],
        palette={"Хороший (Good)": "#81C784", "Плохой (Bad)": "#E57373"},
        legend=False, width=0.45, flierprops=dict(marker="o", markersize=4, markerfacecolor="gray", alpha=0.5)
    )
    axes[0].set_title("Сумма кредита по категориям риска", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Статус заемщика")
    axes[0].set_ylabel("Сумма кредита (DM)")
    axes[0].grid(True)

    sns.boxplot(
        data=df, x=risk_col, y="duration_months", hue=risk_col, ax=axes[1],
        palette={"Хороший (Good)": "#81C784", "Плохой (Bad)": "#E57373"},
        legend=False, width=0.45, flierprops=dict(marker="o", markersize=4, markerfacecolor="gray", alpha=0.5)
    )
    axes[1].set_title("Срок кредита по категориям риска", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("Статус заемщика")
    axes[1].set_ylabel("Срок (мес.)")
    axes[1].grid(True)

    sns.boxplot(
        data=df, x=risk_col, y="age", hue=risk_col, ax=axes[2],
        palette={"Хороший (Good)": "#81C784", "Плохой (Bad)": "#E57373"},
        legend=False, width=0.45, flierprops=dict(marker="o", markersize=4, markerfacecolor="gray", alpha=0.5)
    )
    axes[2].set_title("Возраст по категориям риска", fontsize=11, fontweight="bold")
    axes[2].set_xlabel("Статус заемщика")
    axes[2].set_ylabel("Возраст (лет)")
    axes[2].grid(True)

    plt.tight_layout()
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    return output_path


def plot_correlation_heatmap(df: pd.DataFrame, output_path: Path) -> Path:
    """
    Строит тепловую карту корреляционной матрицы числовых признаков и флага дефолта.
    """
    num_cols = ["duration_months", "credit_amount", "installment_rate", "residence_since", "age", "existing_credits", "people_liable"]
    if "is_bad_risk" in df.columns:
        num_cols.append("is_bad_risk")

    corr = df[num_cols].corr()

    labels_ru = {
        "duration_months": "Срок (мес.)",
        "credit_amount": "Сумма кредита",
        "installment_rate": "Ставка платежа (%)",
        "residence_since": "Срок проживания",
        "age": "Возраст",
        "existing_credits": "Число кредитов",
        "people_liable": "Число иждивенцев",
        "is_bad_risk": "Дефолт"
    }
    corr_named = corr.rename(index=labels_ru, columns=labels_ru)

    plt.figure(figsize=(9, 7))
    sns.heatmap(
        corr_named,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        linewidths=0.5,
        cbar_kws={"label": "Коэффициент корреляции Пирсона"},
        square=True
    )
    plt.title("Корреляционная матрица числовых характеристик", fontsize=13, fontweight="bold", pad=15)
    plt.tight_layout()

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    return output_path


def plot_categorical_bars(df: pd.DataFrame, output_path: Path) -> Path:
    """
    Строит столбчатые диаграммы ключевых категориальных факторов с разделением по кредитному риску.
    """
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    risk_col = "credit_risk_desc" if "credit_risk_desc" in df.columns else "credit_risk"

    sns.countplot(
        data=df, y="checking_status_desc", hue=risk_col, ax=axes[0, 0],
        palette={"Хороший (Good)": "#2E7D32", "Плохой (Bad)": "#D32F2F"}
    )
    axes[0, 0].set_title("Статус текущего счета", fontsize=11, fontweight="bold")
    axes[0, 0].set_xlabel("Количество клиентов")
    axes[0, 0].set_ylabel("")
    axes[0, 0].grid(True)

    sns.countplot(
        data=df, y="credit_history_desc", hue=risk_col, ax=axes[0, 1],
        palette={"Хороший (Good)": "#2E7D32", "Плохой (Bad)": "#D32F2F"}
    )
    axes[0, 1].set_title("Кредитная история", fontsize=11, fontweight="bold")
    axes[0, 1].set_xlabel("Количество клиентов")
    axes[0, 1].set_ylabel("")
    axes[0, 1].grid(True)

    sns.countplot(
        data=df, y="savings_account_desc", hue=risk_col, ax=axes[1, 0],
        palette={"Хороший (Good)": "#2E7D32", "Плохой (Bad)": "#D32F2F"}
    )
    axes[1, 0].set_title("Сберегательный счет", fontsize=11, fontweight="bold")
    axes[1, 0].set_xlabel("Количество клиентов")
    axes[1, 0].set_ylabel("")
    axes[1, 0].grid(True)

    sns.countplot(
        data=df, y="housing_desc", hue=risk_col, ax=axes[1, 1],
        palette={"Хороший (Good)": "#2E7D32", "Плохой (Bad)": "#D32F2F"}
    )
    axes[1, 1].set_title("Тип жилья", fontsize=11, fontweight="bold")
    axes[1, 1].set_xlabel("Количество клиентов")
    axes[1, 1].set_ylabel("")
    axes[1, 1].grid(True)

    plt.tight_layout()
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    return output_path


def plot_purpose_risk(df: pd.DataFrame, output_path: Path) -> Path:
    """
    Строит горизонтальную столбчатую диаграмму уровней риска дефолта по целям кредитования.
    """
    purpose_col = "purpose_desc" if "purpose_desc" in df.columns else "purpose"
    bad_flag = df["is_bad_risk"] if "is_bad_risk" in df.columns else (df["credit_risk"] == 2).astype(int)

    df_temp = df.copy()
    df_temp["bad_flag"] = bad_flag

    agg = df_temp.groupby(purpose_col).agg(
        total=("bad_flag", "count"),
        bad_rate=("bad_flag", lambda x: x.mean() * 100)
    ).sort_values(by="bad_rate", ascending=True).reset_index()

    plt.figure(figsize=(10, 6))
    bars = plt.barh(agg[purpose_col], agg["bad_rate"], color="#E65100", alpha=0.85, edgecolor="#BF360C")
    plt.axvline(30.0, color="#B71C1C", linestyle="--", linewidth=1.5, label="Средний уровень дефолта (30%)")
    plt.title("Доля невозврата в зависимости от цели кредита", fontsize=12, fontweight="bold", pad=12)
    plt.xlabel("Доля проблемных заемщиков (%)")
    plt.ylabel("Цель кредита")
    plt.grid(True, axis="x")
    plt.legend()

    for bar in bars:
        width = bar.get_width()
        plt.text(width + 0.8, bar.get_y() + bar.get_height() / 2, f"{width:.1f}%", va="center", fontsize=9, fontweight="bold")

    plt.xlim(0, 50)
    plt.tight_layout()

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    return output_path


def generate_all_plots(df: pd.DataFrame, output_dir: Path) -> dict:
    """
    Генерирует полный комплект визуализаций и возвращает пути к сохраненным файлам.
    """
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    paths = {
        "distributions": plot_numerical_distributions(df, out_dir / "01_numerical_distributions.png"),
        "boxplots": plot_boxplots_by_risk(df, out_dir / "02_boxplots_by_risk.png"),
        "correlation": plot_correlation_heatmap(df, out_dir / "03_correlation_heatmap.png"),
        "categorical_bars": plot_categorical_bars(df, out_dir / "04_categorical_bars.png"),
        "purpose_risk": plot_purpose_risk(df, out_dir / "05_purpose_risk.png")
    }
    return paths
