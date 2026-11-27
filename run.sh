#!/usr/bin/env bash
set -euo pipefail

# Скрипт запуска транслятора
# Использование: ./run.sh input.conf output.json

if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <input.conf> <output.json>"
    exit 1
fi

python -m src -i "$1" -o "$2"