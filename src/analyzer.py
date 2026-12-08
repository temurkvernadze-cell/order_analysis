"""Класс для пакетного анализа заказов интернет-магазина."""

from datetime import datetime
from pathlib import Path

import pandas as pd


class OrderAnalyzer:
    """Читает CSV-файлы заказов, считает метрики и сохраняет отчёт."""

    def __init__(self, data_dir, reports_dir, logs_dir,
                 status_column, delivered_status, amount_column,
                 output_file, error_log_file):
        self.data_dir = Path(data_dir)
        self.reports_dir = Path(reports_dir)
        self.logs_dir = Path(logs_dir)
        self.status_column = status_column
        self.delivered_status = delivered_status
        self.amount_column = amount_column
        self.output_file = output_file
        self.error_log_file = error_log_file

        # Создаём папки, если их ещё нет
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

        # Счётчики для итога в консоли
        self.processed_count = 0
        self.error_count = 0

    def _write_error(self, file_name, message):
        """Записывает ошибку в лог-файл."""
        log_path = self.logs_dir / self.error_log_file
        time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{time_str}] Файл: {file_name} | Ошибка: {message}\n"

        with open(log_path, mode="a", encoding="utf-8") as log_file:
            log_file.write(line)

    def load_file(self, file_path):
        """Загружает CSV-файл. При ошибке возвращает None."""
        try:
            data = pd.read_csv(file_path)

            # Пустой файл
            if data.empty:
                raise ValueError("файл пустой")

            # Проверяем нужные колонки
            needed = [self.status_column, self.amount_column]
            for col in needed:
                if col not in data.columns:
                    raise ValueError(f"нет колонки '{col}'")

            # total_amount должен быть числом
            data[self.amount_column] = pd.to_numeric(
                data[self.amount_column], errors="raise"
            )

            return data

        except Exception as error:
            self._write_error(Path(file_path).name, str(error))
            return None

    def filter_delivered(self, data):
        """Оставляет только заказы со статусом Delivered."""
        filtered = data[data[self.status_column] == self.delivered_status]
        return filtered

    def calculate_metrics(self, data):
        """Считает выручку, средний чек и количество заказов."""
        order_count = len(data)
        total_revenue = data[self.amount_column].sum()

        if order_count > 0:
            average_check = data[self.amount_column].mean()
        else:
            average_check = 0.0

        metrics = {
            "total_revenue": round(float(total_revenue), 2),
            "average_check": round(float(average_check), 2),
            "order_count": int(order_count),
        }
        return metrics

    def process_file(self, file_path):
        """Обрабатывает один CSV-файл. Возвращает словарь метрик или None."""
        data = self.load_file(file_path)
        if data is None:
            self.error_count += 1
            return None

        try:
            delivered = self.filter_delivered(data)
            metrics = self.calculate_metrics(delivered)
            metrics["file_name"] = Path(file_path).name
            self.processed_count += 1
            return metrics

        except Exception as error:
            self._write_error(Path(file_path).name, str(error))
            self.error_count += 1
            return None

    def process_all(self):
        """Обрабатывает все CSV в папке data/ и сохраняет отчёт."""
        self.processed_count = 0
        self.error_count = 0

        # Находим все csv-файлы
        csv_files = sorted(self.data_dir.glob("*.csv"))

        if not csv_files:
            print(f"В папке {self.data_dir} нет CSV-файлов.")
            return None

        results = []
        for file_path in csv_files:
            print(f"Обработка: {file_path.name}...")
            metrics = self.process_file(file_path)
            if metrics is not None:
                results.append(metrics)

        # Сохраняем общий результат
        if results:
            report = pd.DataFrame(results)
            # Удобный порядок колонок
            columns = ["file_name", "total_revenue", "average_check", "order_count"]
            report = report[columns]

            output_path = self.reports_dir / self.output_file
            report.to_csv(output_path, index=False, encoding="utf-8")
            print(f"Отчёт сохранён: {output_path}")
            return report

        print("Нет успешно обработанных файлов.")
        return None
