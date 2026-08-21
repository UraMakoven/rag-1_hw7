#!/bin/bash

ENV_DIR="env"

if [ ! -d "$ENV_DIR" ]; then
    echo "Ошибка: Виртуальное окружение '$ENV_DIR' не найдено!"
    echo "Пожалуйста, сначала создайте его командой: python3 -m venv $ENV_DIR"
    exit 1
fi

if [ ! -f "requirements.txt" ]; then
    echo "Ошибка: Файл 'requirements.txt' не найден в текущей папке!"
    exit 1
fi

echo "Активация виртуального окружения '$ENV_DIR'..."
if [ -f "$ENV_DIR/bin/activate" ]; then
    # Для Linux / macOS
    source "$ENV_DIR/bin/activate"
else
    echo "Ошибка: Не удалось найти скрипт активации внутри '$ENV_DIR'."
    exit 1
fi

echo "Установка зависимостей из requirements.txt..."
pip install -r requirements.txt

echo "Готово! Все зависимости успешно установлены."
