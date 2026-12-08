"""Точка входа: запуск пакетного анализа заказов."""

import config
from src.analyzer import OrderAnalyzer


def main():
    """Создаёт анализатор, обрабатывает файлы и печатает итог."""
    analyzer = OrderAnalyzer(
        data_dir=config.DATA_DIR,
        reports_dir=config.REPORTS_DIR,
        logs_dir=config.LOGS_DIR,
        status_column=config.STATUS_COLUMN,
        delivered_status=config.DELIVERED_STATUS,
        amount_column=config.AMOUNT_COLUMN,
        output_file=config.OUTPUT_FILE,
        error_log_file=config.ERROR_LOG_FILE,
    )

    report = analyzer.process_all()

    print()
    print("=== Итог ===")
    print(f"Обработано файлов: {analyzer.processed_count}")
    print(f"Файлов с ошибками: {analyzer.error_count}")

    if report is not None:
        print()
        print(report.to_string(index=False))


if __name__ == "__main__":
    main()
