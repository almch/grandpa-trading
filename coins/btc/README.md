# Bitcoin (BTC) Анализ

## 📁 Структура папки
```
coins/btc/
├── data/           # CSV файлы с данными BTC
├── processed/      # Обработанные данные
├── results/        # Результаты анализа
└── README.md       # Эта инструкция
```

## 📊 Требования к данным

### Формат CSV файла:
```csv
timestamp,open,high,low,close,volume
2025-07-01 00:00:00,12345.67,12350.00,12340.00,12348.50,1234.56
2025-07-01 00:05:00,12348.50,12355.00,12345.00,12352.00,2345.67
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

### Базовый анализ BTC
```bash
python3 coin_analyzer.py btc
```

### Анализ с указанием файла
```bash
python3 coin_analyzer.py btc BTC_july_2025.csv
```

### Анализ с кастомными параметрами
```bash
python3 coin_analyzer.py btc BTC_data.csv 0.35 0.45
```

## 📈 Ожидаемые результаты

BTC обычно показывает:
- **Меньше сигналов** чем ETH (более стабильная цена)
- **Более высокий winrate** (менее волатильный)
- **Более низкий RR** (меньшие движения)

## 🔧 Рекомендуемые параметры для BTC

### Консервативные (меньше сигналов, выше качество):
```bash
python3 coin_analyzer.py btc BTC_data.csv 0.35 0.40
```

### Агрессивные (больше сигналов):
```bash
python3 coin_analyzer.py btc BTC_data.csv 0.30 0.50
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
df = pd.read_csv('btc_raw_data.csv')
df['timestamp'] = pd.to_datetime(df['timestamp'])
df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
df.to_csv('coins/btc/data/BTC_july_2025.csv', index=False)
```

## 🎯 Советы для BTC

1. **Используйте большие таймфреймы** - BTC менее волатилен
2. **Увеличьте confidence threshold** - BTC требует более строгих условий
3. **Анализируйте разные периоды** - BTC имеет четкие циклы
4. **Сравнивайте с ETH** - разные характеристики паттернов 