from typing import Dict, List, Optional
import pandas as pd
import numpy as np

from lab3.data_loader import CATEGORICAL_COLUMNS, NUMERICAL_COLUMNS, TARGET_COLUMN


def compute_numerical_summary(df: pd.DataFrame, columns: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Вычисляет подробные описательные статистики для числовых признаков:
    count, mean, std, min, 25%, median (50%), 75%, max, IQR, skewness.
    """
    cols = columns if columns is not None else NUMERICAL_COLUMNS
    valid_cols = [c for c in cols if c in df.columns]

    stats = df[valid_cols].describe().T
    stats["median"] = df[valid_cols].median()
    stats["iqr"] = stats["75%"] - stats["25%"]
    stats["skew"] = df[valid_cols].skew()

    ordered_cols = ["count", "mean", "std", "min", "25%", "median", "75%", "max", "iqr", "skew"]
    return stats[ordered_cols].round(3)


def compute_categorical_frequencies(df: pd.DataFrame, columns: Optional[List[str]] = None) -> Dict[str, pd.DataFrame]:
    """
    Вычисляет частоты и доли распределения для категориальных признаков.
    """
    cols = columns if columns is not None else CATEGORICAL_COLUMNS
    freq_dict: Dict[str, pd.DataFrame] = {}

    for c in cols:
        desc_col = f"{c}_desc" if f"{c}_desc" in df.columns else c
        counts = df[desc_col].value_counts()
        props = df[desc_col].value_counts(normalize=True) * 100
        summary_table = pd.DataFrame({
            "Количество": counts,
            "Доля (%)": props.round(2)
        })
        freq_dict[c] = summary_table

    return freq_dict


def compute_correlation_matrix(df: pd.DataFrame, include_target: bool = True) -> pd.DataFrame:
    """
    Строит матрицу корреляций Пирсона для числовых признаков и флага риска (is_bad_risk).
    """
    cols = list(NUMERICAL_COLUMNS)
    if include_target:
        if "is_bad_risk" in df.columns:
            cols.append("is_bad_risk")
        elif TARGET_COLUMN in df.columns:
            cols.append(TARGET_COLUMN)

    valid_cols = [c for c in cols if c in df.columns]
    return df[valid_cols].corr().round(3)


def compute_aggregations_by_risk(df: pd.DataFrame) -> pd.DataFrame:
    """
    Вычисляет средние и медианные значения числовых признаков в разрезе кредитного риска (Good vs Bad).
    """
    group_col = "credit_risk_desc" if "credit_risk_desc" in df.columns else TARGET_COLUMN
    agg_df = df.groupby(group_col)[NUMERICAL_COLUMNS].agg(["mean", "median"]).round(2)
    return agg_df


def compute_purpose_risk_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    Агрегирует статистику по целям кредита:
    - количество заемщиков,
    - сумма кредитов,
    - средний кредит,
    - средний срок,
    - уровень дефолта (доля невозврата).
    """
    col = "purpose_desc" if "purpose_desc" in df.columns else "purpose"
    df_temp = df.copy()
    if "is_bad_risk" in df_temp.columns:
        df_temp["bad_flag"] = df_temp["is_bad_risk"].astype(int)
    else:
        df_temp["bad_flag"] = (df_temp[TARGET_COLUMN] == 2).astype(int)

    agg = df_temp.groupby(col).agg(
        total_clients=("bad_flag", "count"),
        bad_clients=("bad_flag", "sum"),
        default_rate_pct=("bad_flag", lambda x: np.round(x.mean() * 100, 2)),
        avg_amount=("credit_amount", lambda x: np.round(x.mean(), 2)),
        avg_duration=("duration_months", lambda x: np.round(x.mean(), 1))
    ).sort_values(by="total_clients", ascending=False).reset_index()

    return agg


def compute_age_group_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    Агрегирует статистику по возрастным группам:
    - количество клиентов,
    - доля риска,
    - средняя сумма кредита.
    """
    if "age_group" not in df.columns:
        return pd.DataFrame()

    df_temp = df.copy()
    if "is_bad_risk" in df_temp.columns:
        df_temp["bad_flag"] = df_temp["is_bad_risk"].astype(int)
    else:
        df_temp["bad_flag"] = (df_temp[TARGET_COLUMN] == 2).astype(int)

    agg = df_temp.groupby("age_group", observed=False).agg(
        total_clients=("bad_flag", "count"),
        bad_clients=("bad_flag", "sum"),
        default_rate_pct=("bad_flag", lambda x: np.round(x.mean() * 100, 2)),
        avg_amount=("credit_amount", lambda x: np.round(x.mean(), 2)),
        avg_duration=("duration_months", lambda x: np.round(x.mean(), 1))
    ).reset_index()

    return agg
