"""Настройки проекта order_analysis."""

from pathlib import Path

# Корневая папка проекта (там, где лежит config.py)
BASE_DIR = Path(__file__).resolve().parent

# Пути к папкам
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"

# Имя итогового отчёта
OUTPUT_FILE = "summary_report.csv"

# Имя лог-файла с ошибками
ERROR_LOG_FILE = "errors.log"

# Колонка статуса и нужное значение для фильтрации
STATUS_COLUMN = "status"
DELIVERED_STATUS = "Delivered"

# Колонка суммы заказа
AMOUNT_COLUMN = "total_amount"
