"""
Модуль предобработки данных: обработка пропусков, кодирование категориальных признаков
и формирование производных признаков (Feature Engineering).
"""

from typing import Dict, List, Optional, Tuple
import pandas as pd
from sklearn.preprocessing import LabelEncoder

from lab3.data_loader import (
    CATEGORICAL_COLUMNS,
    NUMERICAL_COLUMNS,
    TARGET_COLUMN,
    decode_categorical_features,
    load_raw_data,
)


def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Проверяет и заполняет пропущенные значения:
    - числовые признаки заполняются медианой;
    - категориальные признаки заполняются модой.
    """
    df_clean = df.copy()
    for col in df_clean.columns:
        if df_clean[col].isnull().sum() > 0:
            if col in NUMERICAL_COLUMNS:
                df_clean[col] = df_clean[col].fillna(df_clean[col].median())
            else:
                df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0])
    return df_clean


def encode_categorical_features(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None
) -> Tuple[pd.DataFrame, Dict[str, LabelEncoder]]:
    """
    Выполняет кодирование категориальных признаков методом Label Encoding.
    Возвращает:
      - датафрейм с закодированными столбцами (с суффиксом _encoded);
      - словарь обученных LabelEncoder для каждого признака.
    """
    df_encoded = df.copy()
    encoders: Dict[str, LabelEncoder] = {}
    cols_to_encode = columns if columns is not None else CATEGORICAL_COLUMNS

    for col in cols_to_encode:
        if col in df_encoded.columns:
            le = LabelEncoder()
            df_encoded[f"{col}_encoded"] = le.fit_transform(df_encoded[col].astype(str))
            encoders[col] = le

    return df_encoded, encoders


def add_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Добавляет производные признаки:
      - is_bad_risk: 1 если credit_risk == 2 (дефолт/плохой риск), 0 если credit_risk == 1 (надежный);
      - age_group: возрастная категория ('<25', '25-35', '36-50', '>50');
      - credit_amount_group: диапазон суммы кредита;
      - duration_group: диапазон срока кредита.
    """
    df_feat = df.copy()

    if TARGET_COLUMN in df_feat.columns:
        df_feat["is_bad_risk"] = (df_feat[TARGET_COLUMN] == 2).astype(int)

    if "age" in df_feat.columns:
        df_feat["age_group"] = pd.cut(
            df_feat["age"],
            bins=[0, 25, 35, 50, 100],
            labels=["<25", "25-35", "36-50", ">50"],
            right=False
        )

    if "credit_amount" in df_feat.columns:
        df_feat["credit_amount_group"] = pd.cut(
            df_feat["credit_amount"],
            bins=[0, 2000, 5000, 10000, 50000],
            labels=["Низкий (<2k)", "Средний (2k-5k)", "Высокий (5k-10k)", "Очень высокий (>10k)"],
            right=False
        )

    if "duration_months" in df_feat.columns:
        df_feat["duration_group"] = pd.cut(
            df_feat["duration_months"],
            bins=[0, 12, 24, 36, 120],
            labels=["Краткосрочный (<=12 мес)", "Среднесрочный (13-24 мес)", "Долгосрочный (25-36 мес)", "Сверхдлинный (>36 мес)"],
            right=True
        )

    return df_feat


def prepare_dataset(filepath: Optional[str] = None) -> Tuple[pd.DataFrame, Dict[str, LabelEncoder]]:
    """
    Полный конвейер подготовки данных:
      1. Загрузка данных.
      2. Проверка и обработка пропусков.
      3. Расшифровка категориальных кодов.
      4. Label Encoding категориальных признаков.
      5. Добавление производных признаков (когорты, бинарный таргет).
    """
    raw_df = load_raw_data(filepath)
    clean_df = handle_missing_values(raw_df)
    decoded_df = decode_categorical_features(clean_df)
    encoded_df, encoders = encode_categorical_features(decoded_df)
    final_df = add_derived_features(encoded_df)
    return final_df, encoders
