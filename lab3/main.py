"""
Главный исполняемый скрипт лабораторной работы № 3:
«Обработка данных на языке Python. Анализ набора данных German Credit Data».

Выполняет:
  1. Загрузку и подготовку данных.
  2. Статистический и корреляционный анализ.
  3. Построение и сохранение графиков.
  4. Запись в SQLite базу данных и выполнение SQL-запросов.
"""

import sys
from pathlib import Path
import argparse
import pandas as pd

from lab3.data_loader import check_missing_values
from lab3.preprocessing import prepare_dataset
from lab3.statistics import (
    compute_numerical_summary,
    compute_correlation_matrix,
    compute_purpose_risk_stats,
    compute_age_group_stats,
)
from lab3.visualization import generate_all_plots
from lab3.database import (
    init_db,
    insert_dataframe,
    ANALYTICAL_QUERIES,
    run_all_analytical_queries,
    DEFAULT_DB_PATH
)


def run_pipeline(figures_dir: Path, db_path: Path, verbose: bool = True):
    """Запускает полный конвейер анализа набора данных German Credit Data."""
    print("Анализ набора данных German Credit Data")

    print("\n1. Загрузка и подготовка данных...")
    df, encoders = prepare_dataset()
    print(f"Загружено записей: {len(df)}, признаков: {df.shape[1]}")

    missing = check_missing_values(df)
    print(f"Пропущенных значений: {missing.sum()}")
    print(f"Закодировано категориальных признаков: {len(encoders)}")

    print("\n2. Описательная статистика и корреляции...")
    num_summary = compute_numerical_summary(df)
    print("\nСводная статистика числовых признаков:")
    print(num_summary.to_string())

    corr_matrix = compute_correlation_matrix(df)
    print("\nКорреляция числовых признаков с риском дефолта:")
    if "is_bad_risk" in corr_matrix.columns:
        print(corr_matrix["is_bad_risk"].sort_values(ascending=False).to_string())

    print("\n3. Построение графиков...")
    plot_paths = generate_all_plots(df, figures_dir)
    for name, p in plot_paths.items():
        print(f"  Сохранен график {name}: {p.name}")

    print("\n4. Работа с базой данных SQLite...")
    init_db(db_path, drop_existing=True)
    rows_inserted = insert_dataframe(df, db_path)
    print(f"База данных: {db_path.name}, вставлено строк: {rows_inserted}")

    print("\n5. Аналитические SQL-запросы:")
    query_results = run_all_analytical_queries(db_path)

    for q_key, q_info in ANALYTICAL_QUERIES.items():
        print("\n" + "-" * 60)
        print(q_info["title"])
        print("-" * 60)
        print(query_results[q_key].to_string(index=False))

    print("\nГотово.")


def main():
    parser = argparse.ArgumentParser(description="German Credit Data Analysis (Lab 3)")
    parser.add_argument("--figures-dir", type=Path, default=Path(__file__).parent / "figures", help="Каталог сохранения графиков")
    parser.add_argument("--db-path", type=Path, default=DEFAULT_DB_PATH, help="Путь к файлу базы данных SQLite")
    args = parser.parse_args()

    run_pipeline(args.figures_dir, args.db_path)


if __name__ == "__main__":
    main()
