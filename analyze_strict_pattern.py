#!/usr/bin/env python3
"""
Анализ winrate и среднего риск-ревард по строгому паттерну на ETH за июль 2025
"""
from data_loader import DataLoader
from config import STRATEGY_CONFIG
from datetime import timedelta
import pandas as pd

eth_file = "data/ETH_combined_july_2025.csv"
data_loader = DataLoader()
candles = data_loader.load_from_csv(eth_file)

if not candles:
    print("❌ Ошибка загрузки данных ETH")
    exit(1)

print(f"✅ Загружено {len(candles)} свечей ETH")

df = pd.DataFrame([{ 'timestamp': c.timestamp, 'open': c.open, 'high': c.high, 'low': c.low, 'close': c.close, 'volume': c.volume } for c in candles])

signals = []
window = 3
n = len(df)
for i in range(window, n-200):
    if not (df['high'][i] == max(df['high'][i-window:i+window+1])):
        continue
    idx1 = i
    price1 = df['high'][idx1]
    found2 = False
    for j in range(idx1+1, min(idx1+50, n-window)):
        if df['low'][j] == min(df['low'][j-window:j+window+1]):
            idx2 = j
            price2 = df['low'][idx2]
            found2 = True
            break
    if not found2:
        continue
    found3 = False
    for k in range(idx2+1, min(idx2+50, n)):
        price = df['high'][k]
        if abs(price - price1)/price1 <= 0.001:
            idx3 = k
            found3 = True
            break
    if not found3:
        continue
    found4 = False
    max4 = price1
    idx4 = None
    for m in range(idx3+1, min(idx3+50, n-window)):
        if df['high'][m] == max(df['high'][m-window:m+window+1]) and df['high'][m] > price1:
            idx4 = m
            price4 = df['high'][idx4]
            found4 = True
            break
    if not found4:
        continue
    zone_low = price2 + 0.37 * (price4 - price2)
    zone_high = price2 + 0.40 * (price4 - price2)
    entry_idx = None
    for t in range(idx4+1, min(idx4+37, n)):
        if df['low'][t] <= zone_high and df['high'][t] >= zone_low:
            entry_idx = t
            entry_price = min(max(df['open'][t], zone_low), zone_high)
            break
    if entry_idx is None:
        continue
    stop_loss = price2
    take_profit = price2 + 0.764 * (price4 - price2)
    # Risk/Reward
    risk = entry_price - stop_loss
    reward = take_profit - entry_price
    rr = reward / risk if risk > 0 else None
    signals.append({
        'entry_idx': entry_idx,
        'entry_price': entry_price,
        'stop_loss': stop_loss,
        'take_profit': take_profit,
        'entry_time': df['timestamp'][entry_idx],
        'idx1': idx1, 'idx2': idx2, 'idx3': idx3, 'idx4': idx4,
        'rr': rr
    })

print(f"\nВсего строгих сигналов: {len(signals)}")

win = 0
loss = 0
open_trades = 0
rr_list = []
for sig in signals:
    entry_idx = sig['entry_idx']
    entry_price = sig['entry_price']
    stop_loss = sig['stop_loss']
    take_profit = sig['take_profit']
    rr = sig['rr']
    triggered = False
    for cidx in range(entry_idx+1, min(entry_idx+100, n)):
        row = df.iloc[cidx]
        if row['low'] <= stop_loss:
            loss += 1
            rr_list.append(rr)
            triggered = True
            break
        if row['high'] >= take_profit:
            win += 1
            rr_list.append(rr)
            triggered = True
            break
    if not triggered:
        open_trades += 1

n_trades = win + loss
winrate = (win / n_trades * 100) if n_trades > 0 else 0
mean_rr = sum([x for x in rr_list if x is not None]) / len(rr_list) if rr_list else 0
print(f"\n📊 РЕЗУЛЬТАТЫ ПО СТРОГОМУ ПАТТЕРНУ ЗА ИЮЛЬ 2025:")
print(f"  Всего сигналов: {len(signals)}")
print(f"  Отыгранных сделок: {n_trades}")
print(f"  Прибыльных (TP): {win}")
print(f"  Убыточных (SL): {loss}")
print(f"  Открытых (не дошли до TP/SL): {open_trades}")
print(f"  Winrate: {winrate:.2f}%")
print(f"  Средний риск-ревард (RR): {mean_rr:.2f}")
""" RR = (TP - Entry) / (Entry - SL) """

# Фильтрация по RR > 2
rr_threshold = 1.0  # Изменено с 2.0 на 1.0
filtered = [sig for sig in signals if sig['rr'] is not None and sig['rr'] >= rr_threshold]

win_f = 0
loss_f = 0
open_f = 0
for sig in filtered:
    entry_idx = sig['entry_idx']
    entry_price = sig['entry_price']
    stop_loss = sig['stop_loss']
    take_profit = sig['take_profit']
    triggered = False
    for cidx in range(entry_idx+1, min(entry_idx+100, n)):
        row = df.iloc[cidx]
        if row['low'] <= stop_loss:
            loss_f += 1
            triggered = True
            break
        if row['high'] >= take_profit:
            win_f += 1
            triggered = True
            break
    if not triggered:
        open_f += 1

n_trades_f = win_f + loss_f
winrate_f = (win_f / n_trades_f * 100) if n_trades_f > 0 else 0
print(f"\n📊 РЕЗУЛЬТАТЫ ТОЛЬКО ДЛЯ СДЕЛОК С RR >= 1:")
print(f"  Количество сделок: {len(filtered)}")
print(f"  Отыгранных: {n_trades_f}")
print(f"  TP: {win_f}")
print(f"  SL: {loss_f}")
print(f"  Открытых: {open_f}")
print(f"  Winrate: {winrate_f:.2f}%")

# Анализ распределения RR
rr_values = [sig['rr'] for sig in signals if sig['rr'] is not None]
if rr_values:
    rr_values.sort()
    print(f"\n📈 РАСПРЕДЕЛЕНИЕ РИСК-РЕВАРД (RR):")
    print(f"  Всего сделок с RR: {len(rr_values)}")
    print(f"  Минимальный RR: {min(rr_values):.2f}")
    print(f"  Максимальный RR: {max(rr_values):.2f}")
    print(f"  Средний RR: {sum(rr_values)/len(rr_values):.2f}")
    print(f"  Медианный RR: {rr_values[len(rr_values)//2]:.2f}")

    # Группировка по диапазонам
    ranges = [
        (0, 1, "0-1"),
        (1, 1.5, "1-1.5"),
        (1.5, 2, "1.5-2"),
        (2, 3, "2-3"),
        (3, float('inf'), "3+")
    ]

    print(f"\n  Распределение по диапазонам:")
    for min_rr, max_rr, label in ranges:
        count = len([rr for rr in rr_values if min_rr <= rr < max_rr])
        percentage = (count / len(rr_values)) * 100
        print(f"    {label}: {count} сделок ({percentage:.1f}%)")

    # Топ-10 сделок с максимальным RR
    top_rr = sorted([(sig['rr'], sig['entry_time']) for sig in signals if sig['rr'] is not None], reverse=True)[:10]
    print(f"\n  Топ-10 сделок с максимальным RR:")
    for i, (rr, time) in enumerate(top_rr, 1):
        print(f"    {i}. RR={rr:.2f} (время: {time})")
else:
    print(f"\n❌ Нет сделок с рассчитанным RR")

# Примеры сделок
print(f"\n📋 ПРИМЕРЫ СДЕЛОК:")
for i in range(min(3, len(signals))):
    sig = signals[i]
    print(f"\n  Сделка #{i+1}:")
    print(f"    Время входа: {sig['entry_time']}")
    print(f"    Точка входа: {sig['entry_price']:.2f}")
    print(f"    Stop Loss: {sig['stop_loss']:.2f}")
    print(f"    Take Profit: {sig['take_profit']:.2f}")
    print(f"    Риск-ревард: {sig['rr']:.2f}")
    print(f"    Индексы паттерна: P1={sig['idx1']}, P2={sig['idx2']}, P3={sig['idx3']}, P4={sig['idx4']}")

# Детальный анализ первой сделки с RR >= 1
if filtered:
    sig = filtered[0]
    print(f"\n🔍 ДЕТАЛЬНЫЙ АНАЛИЗ СДЕЛКИ С RR >= 1:")
    print(f"  Время входа: {sig['entry_time']}")
    print(f"  Точка входа: {sig['entry_price']:.2f}")
    print(f"  Stop Loss: {sig['stop_loss']:.2f}")
    print(f"  Take Profit: {sig['take_profit']:.2f}")
    print(f"  Риск-ревард: {sig['rr']:.2f}")
    
    # Проверка расчета RR
    risk = sig['entry_price'] - sig['stop_loss']
    reward = sig['take_profit'] - sig['entry_price']
    calculated_rr = reward / risk if risk > 0 else None
    print(f"\n  🔍 ПРОВЕРКА РАСЧЕТА RR:")
    print(f"    Риск (Entry - SL): {sig['entry_price']:.2f} - {sig['stop_loss']:.2f} = {risk:.2f}")
    print(f"    Ревард (TP - Entry): {sig['take_profit']:.2f} - {sig['entry_price']:.2f} = {reward:.2f}")
    print(f"    RR = {reward:.2f} / {risk:.2f} = {calculated_rr:.2f}")
    print(f"    Сохраненный RR: {sig['rr']:.2f}")
    
    # Выводим свечи паттерна
    idx1, idx2, idx3, idx4 = sig['idx1'], sig['idx2'], sig['idx3'], sig['idx4']
    entry_idx = sig['entry_idx']

    print(f"\n  📊 СВЕЧИ ПАТТЕРНА:")
    print(f"  P1 (локальный максимум): {df.iloc[idx1]['timestamp']} - {df.iloc[idx1]['high']:.2f}")
    print(f"  P2 (локальный минимум): {df.iloc[idx2]['timestamp']} - {df.iloc[idx2]['low']:.2f}")
    print(f"  P3 (возврат к P1): {df.iloc[idx3]['timestamp']} - {df.iloc[idx3]['high']:.2f}")
    print(f"  P4 (новый максимум): {df.iloc[idx4]['timestamp']} - {df.iloc[idx4]['high']:.2f}")
    print(f"  Вход: {df.iloc[entry_idx]['timestamp']} - {df.iloc[entry_idx]['close']:.2f}")

    # Показываем несколько свечей до и после входа
    start_idx = max(0, entry_idx - 5)
    end_idx = min(len(df), entry_idx + 10)

    print(f"\n  📈 СВЕЧИ ВОКРУГ ТОЧКИ ВХОДА:")
    for i in range(start_idx, end_idx):
        candle = df.iloc[i]
        marker = ""
        if i == entry_idx:
            marker = " 🎯 ВХОД"
        elif i == idx1:
            marker = " P1"
        elif i == idx2:
            marker = " P2"
        elif i == idx3:
            marker = " P3"
        elif i == idx4:
            marker = " P4"

        print(f"    {candle['timestamp']} - O:{candle['open']:.2f} H:{candle['high']:.2f} L:{candle['low']:.2f} C:{candle['close']:.2f}{marker}")
else:
    print(f"\n❌ Нет сделок с RR >= 1") 