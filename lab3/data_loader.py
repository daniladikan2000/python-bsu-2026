"""
Модуль загрузки и первичной обработки набора данных German Credit Data.
"""

from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd

DEFAULT_DATA_PATH = Path(__file__).resolve().parent / "statlog+german+credit+data" / "german.data"

COLUMN_NAMES: List[str] = [
    "checking_status",
    "duration_months",
    "credit_history",
    "purpose",
    "credit_amount",
    "savings_account",
    "employment_since",
    "installment_rate",
    "personal_status_sex",
    "other_debtors",
    "residence_since",
    "property",
    "age",
    "other_installment_plans",
    "housing",
    "existing_credits",
    "job",
    "people_liable",
    "telephone",
    "foreign_worker",
    "credit_risk"
]

NUMERICAL_COLUMNS: List[str] = [
    "duration_months",
    "credit_amount",
    "installment_rate",
    "residence_since",
    "age",
    "existing_credits",
    "people_liable"
]

CATEGORICAL_COLUMNS: List[str] = [
    "checking_status",
    "credit_history",
    "purpose",
    "savings_account",
    "employment_since",
    "personal_status_sex",
    "other_debtors",
    "property",
    "other_installment_plans",
    "housing",
    "job",
    "telephone",
    "foreign_worker"
]

TARGET_COLUMN: str = "credit_risk"

# Словари расшифровки значений в соответствии со спецификацией german.doc
VALUE_MAPPINGS: Dict[str, Dict[str, str]] = {
    "checking_status": {
        "A11": "< 0 DM",
        "A12": "0 <= ... < 200 DM",
        "A13": ">= 200 DM / зарплатный",
        "A14": "Нет текущего счета"
    },
    "credit_history": {
        "A30": "Кредитов не брал / выплачены",
        "A31": "Все кредиты в этом банке выплачены",
        "A32": "Текущие кредиты выплачиваются вовремя",
        "A33": "Были задержки платежей в прошлом",
        "A34": "Критический счет / кредиты в других банках"
    },
    "purpose": {
        "A40": "Новый автомобиль",
        "A41": "Подержанный автомобиль",
        "A42": "Мебель/оборудование",
        "A43": "Радио/телевидение",
        "A44": "Бытовая техника",
        "A45": "Ремонт",
        "A46": "Образование",
        "A47": "Отпуск",
        "A48": "Переобучение",
        "A49": "Бизнес",
        "A410": "Другое"
    },
    "savings_account": {
        "A61": "< 100 DM",
        "A62": "100 <= ... < 500 DM",
        "A63": "500 <= ... < 1000 DM",
        "A64": ">= 1000 DM",
        "A65": "Неизвестно / нет счета"
    },
    "employment_since": {
        "A71": "Безработный",
        "A72": "< 1 года",
        "A73": "1 <= ... < 4 лет",
        "A74": "4 <= ... < 7 лет",
        "A75": ">= 7 лет"
    },
    "personal_status_sex": {
        "A91": "Мужчина: разведен/живет отдельно",
        "A92": "Женщина: разведена/замужем",
        "A93": "Мужчина: холост",
        "A94": "Мужчина: женат/вдовец",
        "A95": "Женщина: незамужем"
    },
    "other_debtors": {
        "A101": "Нет",
        "A102": "Созаемщик",
        "A103": "Поручитель"
    },
    "property": {
        "A121": "Недвижимость",
        "A122": "Страхование жизни/стройсбережения",
        "A123": "Автомобиль или другое",
        "A124": "Неизвестно / нет имущества"
    },
    "other_installment_plans": {
        "A141": "Банк",
        "A142": "Магазины",
        "A143": "Нет"
    },
    "housing": {
        "A151": "Аренда",
        "A152": "Собственное",
        "A153": "Бесплатное"
    },
    "job": {
        "A171": "Безработный / неквалиф. нерезидент",
        "A172": "Неквалифицированный резидент",
        "A173": "Квалифицированный специалист",
        "A174": "Руководитель / частный бизнес"
    },
    "telephone": {
        "A191": "Нет",
        "A192": "Есть (на имя клиента)"
    },
    "foreign_worker": {
        "A201": "Да",
        "A202": "Нет"
    },
    "credit_risk": {
        "1": "Хороший (Good)",
        "2": "Плохой (Bad)",
        1: "Хороший (Good)",
        2: "Плохой (Bad)"
    }
}


def load_raw_data(filepath: Optional[Path] = None) -> pd.DataFrame:
    """
    Загружает файл german.data, присваивает имена колонкам.
    """
    path = Path(filepath) if filepath else DEFAULT_DATA_PATH
    if not path.exists():
        raise FileNotFoundError(f"Файл данных не найден по пути: {path}")

    df = pd.read_csv(path, sep=r"\s+", names=COLUMN_NAMES, engine="python")
    return df


def check_missing_values(df: pd.DataFrame) -> pd.Series:
    """
    Проверяет наличие пустых (NaN/None) значений по всем столбцам.
    """
    return df.isnull().sum()


def decode_categorical_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Возвращает копию DataFrame с добавленными расшифрованными строковыми значениями
    (столбцы с суффиксом _desc).
    """
    df_decoded = df.copy()
    for col, mapping in VALUE_MAPPINGS.items():
        if col in df_decoded.columns:
            df_decoded[f"{col}_desc"] = df_decoded[col].map(mapping).fillna(df_decoded[col].astype(str))
    return df_decoded
