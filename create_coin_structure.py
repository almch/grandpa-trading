#!/usr/bin/env python3
"""
Скрипт для создания структуры папок для новой монеты
"""

import os
import sys

def create_coin_structure(coin_name):
    """
    Создает структуру папок для новой монеты
    
    Args:
        coin_name (str): Название монеты (btc, ada, sol, etc.)
    """
    coin_name = coin_name.lower()
    base_path = f"coins/{coin_name}"
    
    # Создаем основные папки
    folders = [
        f"{base_path}/data",
        f"{base_path}/processed", 
        f"{base_path}/results"
    ]
    
    print(f"🚀 Создание структуры для {coin_name.upper()}")
    print("=" * 40)
    
    for folder in folders:
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"✅ Создана папка: {folder}")
        else:
            print(f"⚠️  Папка уже существует: {folder}")
    
    # Создаем README файл
    readme_content = f"""# {coin_name.upper()} Анализ

## 📁 Структура папки
```
coins/{coin_name}/
├── data/           # CSV файлы с данными {coin_name.upper()}
├── processed/      # Обработанные данные
├── results/        # Результаты анализа
└── README.md       # Эта инструкция
```

## 📊 Требования к данным

### Формат CSV файла:
```csv
timestamp,open,high,low,close,volume
2025-07-01 00:00:00,1.2345,1.2350,1.2340,1.2348,1234.56
2025-07-01 00:05:00,1.2348,1.2355,1.2345,1.2352,2345.67
...
```

### Обязательные колонки:
- `timestamp` - время в формате YYYY-MM-DD HH:MM:SS
- `open` - цена открытия
- `high` - максимальная цена
- `low` - минимальная цена
- `close` - цена закрытия
- `volume` - объем торгов

## 🚀 Использование

### Базовый анализ {coin_name.upper()}
```bash
python3 coin_analyzer.py {coin_name}
```

### Анализ с указанием файла
```bash
python3 coin_analyzer.py {coin_name} {coin_name.upper()}_july_2025.csv
```

### Анализ с кастомными параметрами
```bash
python3 coin_analyzer.py {coin_name} {coin_name.upper()}_data.csv 0.35 0.45
```

## 📈 Ожидаемые результаты

{coin_name.upper()} обычно показывает:
- **Количество сигналов** зависит от волатильности
- **Winrate** зависит от качества паттернов
- **Риск-ревард** зависит от настроек входа/выхода

## 🔧 Рекомендуемые параметры для {coin_name.upper()}

### Консервативные (меньше сигналов, выше качество):
```bash
python3 coin_analyzer.py {coin_name} {coin_name.upper()}_data.csv 0.35 0.40
```

### Агрессивные (больше сигналов):
```bash
python3 coin_analyzer.py {coin_name} {coin_name.upper()}_data.csv 0.30 0.50
```

## 📋 Примеры файлов данных

### Источники данных:
1. **Binance API** - исторические данные
2. **Yahoo Finance** - CSV экспорт
3. **TradingView** - экспорт данных
4. **CoinGecko API** - исторические цены

### Подготовка данных:
```python
import pandas as pd

# Загрузка и подготовка данных
df = pd.read_csv('{coin_name}_raw_data.csv')
df['timestamp'] = pd.to_datetime(df['timestamp'])
df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
df.to_csv('coins/{coin_name}/data/{coin_name.upper()}_july_2025.csv', index=False)
```

## 🎯 Советы для {coin_name.upper()}

1. **Экспериментируйте с параметрами** - каждая монета уникальна
2. **Анализируйте разные периоды** - паттерны могут меняться
3. **Сравнивайте с другими монетами** - для поиска лучших возможностей
4. **Тестируйте разные таймфреймы** - 5m, 15m, 1h
"""
    
    readme_path = f"{base_path}/README.md"
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"✅ Создан README файл: {readme_path}")
    
    # Создаем пример CSV файла
    example_csv = f"""timestamp,open,high,low,close,volume
2025-07-01 00:00:00,1.2345,1.2350,1.2340,1.2348,1234.56
2025-07-01 00:05:00,1.2348,1.2355,1.2345,1.2352,2345.67
2025-07-01 00:10:00,1.2352,1.2360,1.2350,1.2358,3456.78
2025-07-01 00:15:00,1.2358,1.2365,1.2355,1.2362,4567.89
2025-07-01 00:20:00,1.2362,1.2370,1.2360,1.2368,5678.90"""
    
    example_path = f"{base_path}/data/example_{coin_name.upper()}_data.csv"
    with open(example_path, 'w', encoding='utf-8') as f:
        f.write(example_csv)
    
    print(f"✅ Создан пример CSV файла: {example_path}")
    
    print(f"\n🎉 Структура для {coin_name.upper()} создана!")
    print(f"\n📋 Следующие шаги:")
    print(f"1. Поместите CSV файлы с данными в папку: {base_path}/data/")
    print(f"2. Запустите анализ: python3 coin_analyzer.py {coin_name}")
    print(f"3. Изучите результаты в папке: {base_path}/results/")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 create_coin_structure.py <coin_name>")
        print("Пример: python3 create_coin_structure.py btc")
        print("Пример: python3 create_coin_structure.py ada")
        sys.exit(1)
    
    coin_name = sys.argv[1]
    create_coin_structure(coin_name) 