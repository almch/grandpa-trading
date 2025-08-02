#!/usr/bin/env python3
"""
Анализ winrate по бычьей стратегии на ETH за июль 2025
"""

from data_loader import DataLoader
from strategy import TradingStrategy
from config import STRATEGY_CONFIG

import pandas as pd

# 1. Загрузка данных
eth_file = "data/ETH_combined_july_2025.csv"
data_loader = DataLoader()
candles = data_loader.load_from_csv(eth_file)

if not candles:
    print("❌ Ошибка загрузки данных ETH")
    exit(1)

print(f"✅ Загружено {len(candles)} свечей ETH")

# 2. Поиск паттернов и сигналов
strategy = TradingStrategy(STRATEGY_CONFIG)
swing_points = data_loader.find_swing_points(candles, window=3)
w_patterns = strategy.detect_w_pattern(candles, swing_points)

signals = []
for pattern in w_patterns:
    fib_levels = strategy.calculate_fibonacci_levels(pattern)
    entry_price = fib_levels['0.382']
    stop_loss = fib_levels['0.0']
    take_profit = fib_levels['0.764']
    entry_index = pattern.entry_point.index
    # Условия входа (как в тесте)
    price_tolerance = entry_price * 0.05
    current_price = candles[-1].close
    min_confidence = 0.4
    confidence_ok = pattern.confidence >= min_confidence
    max_distance = entry_price * 0.15
    not_too_far = abs(current_price - entry_price) <= max_distance
    if confidence_ok and not_too_far:
        signals.append({
            'entry_index': entry_index,
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'timestamp': candles[entry_index].timestamp
        })

print(f"\nВсего сигналов: {len(signals)}")

# 3. Анализ отыгрыша сигналов
win = 0
loss = 0
open_trades = 0
results = []

for sig in signals:
    entry_idx = sig['entry_index']
    entry_price = sig['entry_price']
    stop_loss = sig['stop_loss']
    take_profit = sig['take_profit']
    triggered = False
    for c in candles[entry_idx+1:]:
        # Сначала проверяем TP, потом SL (или наоборот, если нужно)
        if c.low <= stop_loss:
            loss += 1
            results.append({'result': 'SL', 'entry_time': sig['timestamp'], 'exit_time': c.timestamp})
            triggered = True
            break
        if c.high >= take_profit:
            win += 1
            results.append({'result': 'TP', 'entry_time': sig['timestamp'], 'exit_time': c.timestamp})
            triggered = True
            break
    if not triggered:
        open_trades += 1
        results.append({'result': 'OPEN', 'entry_time': sig['timestamp'], 'exit_time': None})

# 4. Вывод статистики
n = win + loss
winrate = (win / n * 100) if n > 0 else 0
print(f"\n📊 РЕЗУЛЬТАТЫ ЗА ИЮЛЬ 2025:")
print(f"  Всего сигналов: {len(signals)}")
print(f"  Отыгранных сделок: {n}")
print(f"  Прибыльных (TP): {win}")
print(f"  Убыточных (SL): {loss}")
print(f"  Открытых (не дошли до TP/SL): {open_trades}")
print(f"  Winrate: {winrate:.2f}%") 