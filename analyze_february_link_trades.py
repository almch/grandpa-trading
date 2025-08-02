#!/usr/bin/env python3
"""
Анализ сделок по LINK за февраль 2025 года
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from typing import List, Dict, Tuple

def load_february_link_data():
    """Загружает данные LINK за февраль 2025"""
    file_path = "coins/link/data/LINK_combined_february_2025.csv"
    
    try:
        df = pd.read_csv(file_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        print(f"✅ Загружено {len(df)} свечей LINK за февраль 2025")
        print(f"📅 Период: {df['timestamp'].min()} - {df['timestamp'].max()}")
        return df
    except Exception as e:
        print(f"❌ Ошибка загрузки данных: {e}")
        return None

def find_swing_points(df: pd.DataFrame, window: int = 3) -> List[Dict]:
    """Находит точки свинга (пики и дна)"""
    swing_points = []
    n = len(df)
    
    for i in range(window, n - window):
        # Проверяем максимум
        if df['high'].iloc[i] == df['high'].iloc[i-window:i+window+1].max():
            swing_points.append({
                'timestamp': df['timestamp'].iloc[i],
                'price': df['high'].iloc[i],
                'type': 'high',
                'index': i
            })
        
        # Проверяем минимум
        if df['low'].iloc[i] == df['low'].iloc[i-window:i+window+1].min():
            swing_points.append({
                'timestamp': df['timestamp'].iloc[i],
                'price': df['low'].iloc[i],
                'type': 'low',
                'index': i
            })
    
    return swing_points

def detect_w_patterns(swing_points: List[Dict], df: pd.DataFrame) -> List[Dict]:
    """Обнаруживает бычьи паттерны W"""
    patterns = []
    
    # Фильтруем пики и дна
    highs = [sp for sp in swing_points if sp['type'] == 'high']
    lows = [sp for sp in swing_points if sp['type'] == 'low']
    
    print(f"🔍 Анализ паттернов: {len(highs)} пиков, {len(lows)} днов")
    
    # Ищем паттерны бычьего импульса
    for i in range(len(highs) - 2):
        first_peak = highs[i]  # Точка 1 - первый пик
        
        # Ищем дно после первого пика (точка 2)
        for low in lows:
            if low['index'] <= first_peak['index']:
                continue
                
            # Ищем второй пик после дна (точка 3) - должен быть выше первого
            for j in range(i + 1, len(highs)):
                second_peak = highs[j]
                if second_peak['index'] <= low['index']:
                    continue
                
                # Второй пик должен быть выше первого
                if second_peak['price'] <= first_peak['price']:
                    continue
                
                # Ищем главную вершину (точка 4) - самая высокая
                for k in range(j + 1, len(highs)):
                    main_peak = highs[k]
                    if main_peak['index'] <= second_peak['index']:
                        continue
                    
                    # Главная вершина должна быть выше второго пика
                    if main_peak['price'] <= second_peak['price']:
                        continue
                    
                    # Ищем точку входа (точка 5) - откат от главной вершины
                    for retrace_low in lows:
                        if retrace_low['index'] <= main_peak['index']:
                            continue
                        
                        # Точка входа должна быть чуть ниже первого пика
                        if retrace_low['price'] > first_peak['price']:
                            continue
                        
                        # Проверяем минимальную высоту паттерна
                        pattern_height = main_peak['price'] - low['price']
                        min_height = low['price'] * 0.005  # 0.5%
                        
                        if pattern_height > min_height:
                            pattern = {
                                'first_peak': first_peak,
                                'low': low,
                                'second_peak': second_peak,
                                'main_peak': main_peak,
                                'entry_point': retrace_low,
                                'pattern_height': pattern_height,
                                'entry_price': retrace_low['price'],
                                'stop_loss': low['price'],
                                'take_profit': low['price'] + 0.764 * pattern_height
                            }
                            patterns.append(pattern)
                            break
                    if len(patterns) > 0 and patterns[-1]['main_peak'] == main_peak:
                        break
                if len(patterns) > 0 and patterns[-1]['second_peak'] == second_peak:
                    break
            if len(patterns) > 0 and patterns[-1]['low'] == low:
                break
    
    return patterns

def analyze_trade_example(df: pd.DataFrame, pattern: Dict) -> Dict:
    """Анализирует конкретную сделку"""
    entry_idx = pattern['entry_point']['index']
    entry_price = pattern['entry_price']
    stop_loss = pattern['stop_loss']
    take_profit = pattern['take_profit']
    
    # Анализируем результат сделки
    result = {
        'entry_time': pattern['entry_point']['timestamp'],
        'entry_price': entry_price,
        'stop_loss': stop_loss,
        'take_profit': take_profit,
        'pattern_points': {
            'first_peak': pattern['first_peak'],
            'low': pattern['low'],
            'second_peak': pattern['second_peak'],
            'main_peak': pattern['main_peak'],
            'entry_point': pattern['entry_point']
        },
        'outcome': None,
        'exit_time': None,
        'exit_price': None,
        'pnl': None,
        'risk_reward': None
    }
    
    # Проверяем результат сделки
    for i in range(entry_idx + 1, min(entry_idx + 100, len(df))):
        row = df.iloc[i]
        
        # Проверяем стоп-лосс
        if row['low'] <= stop_loss:
            result['outcome'] = 'LOSS'
            result['exit_time'] = row['timestamp']
            result['exit_price'] = stop_loss
            result['pnl'] = (stop_loss - entry_price) / entry_price * 100
            break
        
        # Проверяем тейк-профит
        if row['high'] >= take_profit:
            result['outcome'] = 'WIN'
            result['exit_time'] = row['timestamp']
            result['exit_price'] = take_profit
            result['pnl'] = (take_profit - entry_price) / entry_price * 100
            break
    
    # Рассчитываем риск-ревард
    risk = entry_price - stop_loss
    reward = take_profit - entry_price
    if risk > 0:
        result['risk_reward'] = reward / risk
    
    return result

def print_trade_example(trade: Dict):
    """Выводит информацию о сделке"""
    print("\n" + "="*60)
    print("📈 ПРИМЕР СДЕЛКИ ПО LINK (ФЕВРАЛЬ 2025)")
    print("="*60)
    
    print(f"🕐 Время входа: {trade['entry_time']}")
    print(f"💰 Цена входа: ${trade['entry_price']:.4f}")
    print(f"🛑 Стоп-лосс: ${trade['stop_loss']:.4f}")
    print(f"🎯 Тейк-профит: ${trade['take_profit']:.4f}")
    
    if trade['risk_reward']:
        print(f"⚖️  Риск-ревард: 1:{trade['risk_reward']:.2f}")
    
    print("\n📍 Точки паттерна:")
    points = trade['pattern_points']
    print(f"  1️⃣  Первый пик: {points['first_peak']['timestamp']} - ${points['first_peak']['price']:.4f}")
    print(f"  2️⃣  Дно: {points['low']['timestamp']} - ${points['low']['price']:.4f}")
    print(f"  3️⃣  Второй пик: {points['second_peak']['timestamp']} - ${points['second_peak']['price']:.4f}")
    print(f"  4️⃣  Главная вершина: {points['main_peak']['timestamp']} - ${points['main_peak']['price']:.4f}")
    print(f"  5️⃣  Точка входа: {points['entry_point']['timestamp']} - ${points['entry_point']['price']:.4f}")
    
    if trade['outcome']:
        print(f"\n📊 Результат: {trade['outcome']}")
        print(f"🕐 Время выхода: {trade['exit_time']}")
        print(f"💰 Цена выхода: ${trade['exit_price']:.4f}")
        print(f"📈 P&L: {trade['pnl']:.2f}%")
    else:
        print(f"\n📊 Результат: Сделка не завершена в анализируемом периоде")

def main():
    """Основная функция анализа"""
    print("🔍 АНАЛИЗ СДЕЛОК ПО LINK ЗА ФЕВРАЛЬ 2025")
    print("="*60)
    
    # Загружаем данные
    df = load_february_link_data()
    if df is None:
        return
    
    # Находим точки свинга
    print("\n🔍 Поиск точек свинга...")
    swing_points = find_swing_points(df, window=3)
    print(f"✅ Найдено {len(swing_points)} точек свинга")
    
    # Обнаруживаем паттерны
    print("\n🔍 Обнаружение паттернов W...")
    patterns = detect_w_patterns(swing_points, df)
    print(f"✅ Найдено {len(patterns)} паттернов W")
    
    if not patterns:
        print("❌ Паттерны не найдены")
        return
    
    # Анализируем сделки
    print("\n📊 Анализ сделок...")
    trades = []
    
    for pattern in patterns:
        trade = analyze_trade_example(df, pattern)
        trades.append(trade)
    
    # Статистика
    completed_trades = [t for t in trades if t['outcome']]
    wins = [t for t in completed_trades if t['outcome'] == 'WIN']
    losses = [t for t in completed_trades if t['outcome'] == 'LOSS']
    
    print(f"\n📈 СТАТИСТИКА СДЕЛОК:")
    print(f"Всего паттернов: {len(patterns)}")
    print(f"Завершенных сделок: {len(completed_trades)}")
    print(f"Прибыльных: {len(wins)}")
    print(f"Убыточных: {len(losses)}")
    
    if completed_trades:
        win_rate = len(wins) / len(completed_trades) * 100
        print(f"Винрейт: {win_rate:.1f}%")
        
        if wins:
            avg_win = np.mean([t['pnl'] for t in wins])
            print(f"Средний выигрыш: {avg_win:.2f}%")
        
        if losses:
            avg_loss = np.mean([t['pnl'] for t in losses])
            print(f"Средний проигрыш: {avg_loss:.2f}%")
    
    # Показываем лучший пример
    if completed_trades:
        best_trade = max(completed_trades, key=lambda x: x['pnl'] if x['pnl'] else -999)
        print_trade_example(best_trade)
    
    # Показываем первый найденный паттерн как пример
    if patterns:
        first_trade = analyze_trade_example(df, patterns[0])
        print_trade_example(first_trade)

if __name__ == "__main__":
    main()