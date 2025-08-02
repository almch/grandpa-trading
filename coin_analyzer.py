#!/usr/bin/env python3
"""
Универсальный анализатор паттернов для любой монеты
Поддерживает анализ bullish impulse wave паттерна с настраиваемыми параметрами
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys

def load_coin_data(coin_name, data_file=None):
    """
    Загружает данные для указанной монеты
    
    Args:
        coin_name (str): Название монеты (eth, btc, ada, etc.)
        data_file (str): Имя файла с данными (если None, ищет стандартные файлы)
    
    Returns:
        pd.DataFrame: Данные монеты
    """
    coin_path = f"coins/{coin_name}"
    
    if not os.path.exists(coin_path):
        print(f"❌ Папка {coin_path} не найдена!")
        print(f"Создайте папку {coin_path}/data/ и поместите туда CSV файлы с данными")
        return None
    
    data_path = f"{coin_path}/data"
    
    if not os.path.exists(data_path):
        print(f"❌ Папка {data_path} не найдена!")
        return None
    
    # Если файл не указан, ищем подходящий
    if data_file is None:
        # Ищем файлы с данными
        files = [f for f in os.listdir(data_path) if f.endswith('.csv')]
        if not files:
            print(f"❌ В папке {data_path} нет CSV файлов!")
            return None
        
        # Берем первый найденный файл
        data_file = files[0]
        print(f"📁 Используем файл: {data_file}")
    
    file_path = f"{data_path}/{data_file}"
    
    if not os.path.exists(file_path):
        print(f"❌ Файл {file_path} не найден!")
        return None
    
    try:
        # Пробуем разные форматы CSV
        df = pd.read_csv(file_path)
        
        # Проверяем наличие необходимых колонок
        required_columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"❌ В файле отсутствуют колонки: {missing_columns}")
            print(f"Доступные колонки: {list(df.columns)}")
            return None
        
        # Конвертируем timestamp в datetime если нужно
        if df['timestamp'].dtype == 'object':
            try:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            except:
                print("❌ Не удалось конвертировать timestamp в datetime")
                return None
        
        print(f"✅ Загружено {len(df)} свечей из {file_path}")
        return df
        
    except Exception as e:
        print(f"❌ Ошибка при загрузке файла: {e}")
        return None

def analyze_bullish_pattern(df, entry_zone_start=0.37, entry_zone_end=0.40, 
                          tp_level=0.764, sl_level=0.0, confidence_threshold=0.7):
    """
    Анализирует bullish impulse wave паттерн
    
    Args:
        df (pd.DataFrame): Данные свечей
        entry_zone_start (float): Начало зоны входа (0.37 = 37%)
        entry_zone_end (float): Конец зоны входа (0.40 = 40%)
        tp_level (float): Уровень take profit (0.764 = 76.4%)
        sl_level (float): Уровень stop loss (0.0 = под минимумом)
        confidence_threshold (float): Минимальный уровень уверенности
    
    Returns:
        list: Список сигналов
    """
    signals = []
    n = len(df)
    window = 5
    
    print(f"🔍 Поиск паттернов с параметрами:")
    print(f"  Зона входа: {entry_zone_start*100:.0f}%-{entry_zone_end*100:.0f}%")
    print(f"  Take Profit: {tp_level*100:.1f}%")
    print(f"  Stop Loss: под минимумом")
    print(f"  Уверенность: {confidence_threshold*100:.0f}%")
    
    for idx1 in range(window, n-window):
        # Точка 1 - локальный максимум
        if df['high'][idx1] != max(df['high'][idx1-window:idx1+window+1]):
            continue
        price1 = df['high'][idx1]
        
        # Точка 2 - локальный минимум после точки 1
        idx2 = None
        for j in range(idx1+1, min(idx1+50, n-window)):
            if df['low'][j] == min(df['low'][j-window:j+window+1]):
                idx2 = j
                price2 = df['low'][idx2]
                break
        if idx2 is None:
            continue
        
        # Точка 3 - возвращение к уровню точки 1 (±0.1%)
        idx3 = None
        tolerance = price1 * 0.001  # ±0.1%
        for k in range(idx2+1, min(idx2+50, n-window)):
            if abs(df['high'][k] - price1) <= tolerance:
                idx3 = k
                price3 = df['high'][idx3]
                break
        if idx3 is None:
            continue
        
        # Точка 4 - новый максимум после точки 3
        idx4 = None
        for m in range(idx3+1, min(idx3+50, n-window)):
            if df['high'][m] == max(df['high'][m-window:m+window+1]) and df['high'][m] > price1:
                idx4 = m
                price4 = df['high'][idx4]
                break
        if idx4 is None:
            continue
        
        # Проверяем временные ограничения (3 часа после P4)
        time_limit = 3 * 12  # 3 часа = 12 свечей по 5 минут
        if idx4 + time_limit >= n:
            continue
        
        # Зона входа
        zone_low = price2 + entry_zone_start * (price4 - price2)
        zone_high = price2 + entry_zone_end * (price4 - price2)
        
        # Поиск точки входа
        entry_idx = None
        for t in range(idx4+1, min(idx4+37, n)):  # 37 свечей = ~3 часа
            if df['low'][t] <= zone_high and df['high'][t] >= zone_low:
                entry_idx = t
                entry_price = min(max(df['open'][t], zone_low), zone_high)
                break
        if entry_idx is None:
            continue
        
        # Уровни SL и TP
        stop_loss = price2
        take_profit = price2 + tp_level * (price4 - price2)
        
        # Расчет уверенности паттерна
        confidence = calculate_pattern_confidence(df, idx1, idx2, idx3, idx4, price1, price2, price3, price4)
        
        # Проверяем условия входа
        current_price = df['close'][entry_idx]
        entry_ratio = (entry_price - price2) / (price4 - price2)
        
        if (entry_zone_start <= entry_ratio <= entry_zone_end and
            current_price > stop_loss and
            confidence >= confidence_threshold and
            abs(current_price - entry_price) / entry_price <= 0.15):
            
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
                'rr': rr,
                'confidence': confidence
            })
    
    return signals

def calculate_pattern_confidence(df, idx1, idx2, idx3, idx4, price1, price2, price3, price4):
    """Рассчитывает уверенность в паттерне"""
    confidence = 0.0
    
    # Структурная правильность
    if price3 > price1 and price4 > price3:
        confidence += 0.3
    
    # Качество отката к P1
    retracement_quality = abs(price3 - price1) / price1
    if retracement_quality <= 0.001:  # ±0.1%
        confidence += 0.3
    
    # Сила тренда
    trend_strength = (price4 - price2) / price2
    if trend_strength > 0.01:  # >1%
        confidence += 0.2
    
    # Объем
    avg_volume = df['volume'][idx1:idx4+1].mean()
    if avg_volume > df['volume'].mean():
        confidence += 0.2
    
    return confidence

def backtest_signals(df, signals):
    """Бэктестирует сигналы"""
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
        
        for cidx in range(entry_idx+1, min(entry_idx+100, len(df))):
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
    
    return win, loss, open_trades, rr_list

def analyze_coin(coin_name, data_file=None, entry_zone_start=0.37, entry_zone_end=0.40):
    """
    Основная функция анализа монеты
    
    Args:
        coin_name (str): Название монеты
        data_file (str): Имя файла с данными
        entry_zone_start (float): Начало зоны входа
        entry_zone_end (float): Конец зоны входа
    """
    print(f"🚀 АНАЛИЗ МОНЕТЫ: {coin_name.upper()}")
    print("=" * 50)
    
    # Загружаем данные
    df = load_coin_data(coin_name, data_file)
    if df is None:
        return
    
    # Анализируем паттерны
    signals = analyze_bullish_pattern(df, entry_zone_start, entry_zone_end)
    
    if not signals:
        print("❌ Паттерны не найдены!")
        return
    
    print(f"\n✅ Найдено {len(signals)} сигналов")
    
    # Бэктестируем
    win, loss, open_trades, rr_list = backtest_signals(df, signals)
    
    n_trades = win + loss
    winrate = (win / n_trades * 100) if n_trades > 0 else 0
    mean_rr = sum([x for x in rr_list if x is not None]) / len(rr_list) if rr_list else 0
    
    # Выводим результаты
    print(f"\n📊 РЕЗУЛЬТАТЫ АНАЛИЗА {coin_name.upper()}:")
    print(f"  Всего сигналов: {len(signals)}")
    print(f"  Отыгранных сделок: {n_trades}")
    print(f"  Прибыльных (TP): {win}")
    print(f"  Убыточных (SL): {loss}")
    print(f"  Открытых: {open_trades}")
    print(f"  Winrate: {winrate:.2f}%")
    print(f"  Средний риск-ревард (RR): {mean_rr:.2f}")
    
    # Анализ RR
    rr_values = [sig['rr'] for sig in signals if sig['rr'] is not None]
    if rr_values:
        print(f"\n📈 РАСПРЕДЕЛЕНИЕ РИСК-РЕВАРД:")
        print(f"  Минимальный RR: {min(rr_values):.2f}")
        print(f"  Максимальный RR: {max(rr_values):.2f}")
        print(f"  Медианный RR: {sorted(rr_values)[len(rr_values)//2]:.2f}")
        
        # Фильтрация по RR >= 1
        filtered = [sig for sig in signals if sig['rr'] is not None and sig['rr'] >= 1.0]
        if filtered:
            win_f, loss_f, open_f, rr_f = backtest_signals(df, filtered)
            n_trades_f = win_f + loss_f
            winrate_f = (win_f / n_trades_f * 100) if n_trades_f > 0 else 0
            
            print(f"\n📊 РЕЗУЛЬТАТЫ ДЛЯ СДЕЛОК С RR >= 1:")
            print(f"  Количество сделок: {len(filtered)}")
            print(f"  Отыгранных: {n_trades_f}")
            print(f"  TP: {win_f}")
            print(f"  SL: {loss_f}")
            print(f"  Winrate: {winrate_f:.2f}%")
    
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
        print(f"    Уверенность: {sig['confidence']:.2f}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 coin_analyzer.py <coin_name> [data_file] [entry_start] [entry_end]")
        print("Пример: python3 coin_analyzer.py eth")
        print("Пример: python3 coin_analyzer.py btc BTC_data.csv 0.35 0.45")
        sys.exit(1)
    
    coin_name = sys.argv[1].lower()
    data_file = sys.argv[2] if len(sys.argv) > 2 else None
    entry_start = float(sys.argv[3]) if len(sys.argv) > 3 else 0.37
    entry_end = float(sys.argv[4]) if len(sys.argv) > 4 else 0.40
    
    analyze_coin(coin_name, data_file, entry_start, entry_end) 