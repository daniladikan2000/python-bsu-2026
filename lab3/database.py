import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import pandas as pd

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "german_credit.db"

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS german_credit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    checking_status TEXT NOT NULL,
    checking_status_desc TEXT,
    duration_months INTEGER NOT NULL,
    credit_history TEXT NOT NULL,
    credit_history_desc TEXT,
    purpose TEXT NOT NULL,
    purpose_desc TEXT,
    credit_amount INTEGER NOT NULL,
    savings_account TEXT NOT NULL,
    savings_account_desc TEXT,
    employment_since TEXT NOT NULL,
    employment_since_desc TEXT,
    installment_rate INTEGER NOT NULL,
    personal_status_sex TEXT NOT NULL,
    personal_status_sex_desc TEXT,
    other_debtors TEXT NOT NULL,
    other_debtors_desc TEXT,
    residence_since INTEGER NOT NULL,
    property TEXT NOT NULL,
    property_desc TEXT,
    age INTEGER NOT NULL,
    age_group TEXT,
    other_installment_plans TEXT NOT NULL,
    other_installment_plans_desc TEXT,
    housing TEXT NOT NULL,
    housing_desc TEXT,
    existing_credits INTEGER NOT NULL,
    job TEXT NOT NULL,
    job_desc TEXT,
    people_liable INTEGER NOT NULL,
    telephone TEXT NOT NULL,
    foreign_worker TEXT NOT NULL,
    credit_risk INTEGER NOT NULL,
    credit_risk_desc TEXT,
    is_bad_risk INTEGER NOT NULL
);
"""


def init_db(db_path: Optional[Path] = None, drop_existing: bool = True) -> Path:
    """
    Инициализирует базу данных SQLite и создает структуру таблицы german_credit.
    """
    path = Path(db_path) if db_path else DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(path) as conn:
        cursor = conn.cursor()
        if drop_existing:
            cursor.execute("DROP TABLE IF EXISTS german_credit;")
        cursor.execute(CREATE_TABLE_SQL)
        conn.commit()

    return path


def insert_dataframe(df: pd.DataFrame, db_path: Optional[Path] = None) -> int:
    """
    Вставляет обработанный DataFrame в таблицу german_credit базы данных SQLite.
    Возвращает количество вставленных строк.
    """
    path = Path(db_path) if db_path else DEFAULT_DB_PATH

    cols_to_insert = [
        "checking_status", "checking_status_desc",
        "duration_months",
        "credit_history", "credit_history_desc",
        "purpose", "purpose_desc",
        "credit_amount",
        "savings_account", "savings_account_desc",
        "employment_since", "employment_since_desc",
        "installment_rate",
        "personal_status_sex", "personal_status_sex_desc",
        "other_debtors", "other_debtors_desc",
        "residence_since",
        "property", "property_desc",
        "age", "age_group",
        "other_installment_plans", "other_installment_plans_desc",
        "housing", "housing_desc",
        "existing_credits",
        "job", "job_desc",
        "people_liable",
        "telephone",
        "foreign_worker",
        "credit_risk", "credit_risk_desc",
        "is_bad_risk"
    ]
    
    insert_df = pd.DataFrame()
    for col in cols_to_insert:
        if col in df.columns:
            insert_df[col] = df[col]
        else:
            insert_df[col] = None

    for col in insert_df.columns:
        if hasattr(insert_df[col], "cat"):
            insert_df[col] = insert_df[col].astype(str)

    with sqlite3.connect(path) as conn:
        insert_df.to_sql("german_credit", conn, if_exists="append", index=False)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM german_credit;")
        count = cursor.fetchone()[0]

    return count


def execute_query(query: str, db_path: Optional[Path] = None, params: Optional[Tuple] = None) -> pd.DataFrame:
    """
    Выполняет произвольный SELECT SQL-запрос к базе данных и возвращает результат в виде pandas DataFrame.
    """
    path = Path(db_path) if db_path else DEFAULT_DB_PATH
    with sqlite3.connect(path) as conn:
        if params:
            return pd.read_sql_query(query, conn, params=params)
        return pd.read_sql_query(query, conn)


ANALYTICAL_QUERIES: Dict[str, Dict[str, str]] = {
    "query_1_filtered_selection": {
        "title": "Запрос 1. Выборка заемщиков до 25 лет с крупными кредитами (> 4000 DM)",
        "sql": """
            SELECT 
                id,
                age,
                purpose_desc AS purpose,
                credit_amount,
                duration_months,
                credit_risk_desc AS risk_status
            FROM german_credit
            WHERE age < 25 AND credit_amount > 4000
            ORDER BY credit_amount DESC
            LIMIT 5;
        """
    },
    "query_2_risk_aggregates": {
        "title": "Запрос 2. Агрегация среднего размера и срока кредита по кредитному статусу",
        "sql": """
            SELECT 
                credit_risk_desc AS risk_category,
                COUNT(*) AS total_clients,
                ROUND(AVG(credit_amount), 2) AS avg_credit_amount,
                ROUND(AVG(duration_months), 1) AS avg_duration_months,
                ROUND(AVG(age), 1) AS avg_age,
                ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM german_credit), 1) AS percentage_share
            FROM german_credit
            GROUP BY credit_risk_desc;
        """
    },
    "query_3_purpose_statistics": {
        "title": "Запрос 3. Количество заемщиков, средний кредит и процент невозврата по целям кредита",
        "sql": """
            SELECT 
                purpose_desc AS credit_purpose,
                COUNT(*) AS total_clients,
                ROUND(AVG(credit_amount), 2) AS avg_credit_amount,
                ROUND(AVG(duration_months), 1) AS avg_duration_months,
                SUM(is_bad_risk) AS default_clients,
                ROUND(AVG(is_bad_risk) * 100.0, 2) AS default_rate_pct
            FROM german_credit
            GROUP BY purpose_desc
            ORDER BY total_clients DESC;
        """
    },
    "query_4_age_cohorts": {
        "title": "Запрос 4. Распределение заемщиков по возрастным группам и уровень кредитного риска",
        "sql": """
            SELECT 
                age_group,
                COUNT(*) AS clients_count,
                ROUND(AVG(credit_amount), 2) AS avg_credit_amount,
                ROUND(AVG(duration_months), 1) AS avg_duration_months,
                ROUND(AVG(is_bad_risk) * 100.0, 2) AS default_rate_pct
            FROM german_credit
            GROUP BY age_group
            ORDER BY 
                CASE age_group 
                    WHEN '<25' THEN 1 
                    WHEN '25-35' THEN 2 
                    WHEN '36-50' THEN 3 
                    ELSE 4 
                END;
        """
    },
    "query_5_checking_status_risk": {
        "title": "Запрос 5. Влияние статуса текущего счета на надежность заемщика",
        "sql": """
            SELECT 
                checking_status_desc AS checking_account,
                COUNT(*) AS total_clients,
                ROUND(AVG(credit_amount), 2) AS avg_amount,
                SUM(is_bad_risk) AS bad_clients,
                ROUND(AVG(is_bad_risk) * 100.0, 2) AS default_rate_pct
            FROM german_credit
            GROUP BY checking_status_desc
            ORDER BY default_rate_pct DESC;
        """
    },
    "query_6_top_loans": {
        "title": "Запрос 6. Топ-5 крупнейших выданных кредитов и профиль заемщика",
        "sql": """
            SELECT 
                id,
                credit_amount,
                duration_months,
                purpose_desc AS purpose,
                age,
                job_desc AS job,
                credit_risk_desc AS risk_status
            FROM german_credit
            ORDER BY credit_amount DESC
            LIMIT 5;
        """
    }
}


def run_all_analytical_queries(db_path: Optional[Path] = None) -> Dict[str, pd.DataFrame]:
    """
    Выполняет все предопределенные аналитические SQL-запросы и возвращает словарь с результатами.
    """
    results = {}
    for q_key, q_info in ANALYTICAL_QUERIES.items():
        df_res = execute_query(q_info["sql"], db_path)
        results[q_key] = df_res
    return results
