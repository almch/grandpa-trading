#!/usr/bin/env python3
"""
Детальный анализ лучшей сделки по LINK за февраль 2025
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import matplotlib
matplotlib.use('Agg')  # Для работы без GUI

def load_and_analyze_best_trade():
    """Загружает данные и находит лучшую сделку"""
    file_path = "coins/link/data/LINK_combined_february_2025.csv"
    
    try:
        df = pd.read_csv(file_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        print(f"✅ Загружено {len(df)} свечей LINK за февраль 2025")
        return df
    except Exception as e:
        print(f"❌ Ошибка загрузки данных: {e}")
        return None

def find_swing_points(df: pd.DataFrame, window: int = 3):
    """Находит точки свинга"""
    swing_points = []
    n = len(df)
    
    for i in range(window, n - window):
        if df['high'].iloc[i] == df['high'].iloc[i-window:i+window+1].max():
            swing_points.append({
                'timestamp': df['timestamp'].iloc[i],
                'price': df['high'].iloc[i],
                'type': 'high',
                'index': i
            })
        
        if df['low'].iloc[i] == df['low'].iloc[i-window:i+window+1].min():
            swing_points.append({
                'timestamp': df['timestamp'].iloc[i],
                'price': df['low'].iloc[i],
                'type': 'low',
                'index': i
            })
    
    return swing_points

def detect_w_patterns(swing_points, df):
    """Обнаруживает паттерны W"""
    patterns = []
    highs = [sp for sp in swing_points if sp['type'] == 'high']
    lows = [sp for sp in swing_points if sp['type'] == 'low']
    
    for i in range(len(highs) - 2):
        first_peak = highs[i]
        
        for low in lows:
            if low['index'] <= first_peak['index']:
                continue
                
            for j in range(i + 1, len(highs)):
                second_peak = highs[j]
                if second_peak['index'] <= low['index']:
                    continue
                
                if second_peak['price'] <= first_peak['price']:
                    continue
                
                for k in range(j + 1, len(highs)):
                    main_peak = highs[k]
                    if main_peak['index'] <= second_peak['index']:
                        continue
                    
                    if main_peak['price'] <= second_peak['price']:
                        continue
                    
                    for retrace_low in lows:
                        if retrace_low['index'] <= main_peak['index']:
                            continue
                        
                        if retrace_low['price'] > first_peak['price']:
                            continue
                        
                        pattern_height = main_peak['price'] - low['price']
                        min_height = low['price'] * 0.005
                        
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

def analyze_trade_result(df, pattern):
    """Анализирует результат сделки"""
    entry_idx = pattern['entry_point']['index']
    entry_price = pattern['entry_price']
    stop_loss = pattern['stop_loss']
    take_profit = pattern['take_profit']
    
    result = {
        'entry_time': pattern['entry_point']['timestamp'],
        'entry_price': entry_price,
        'stop_loss': stop_loss,
        'take_profit': take_profit,
        'pattern_points': pattern,
        'outcome': None,
        'exit_time': None,
        'exit_price': None,
        'pnl': None,
        'risk_reward': None
    }
    
    for i in range(entry_idx + 1, min(entry_idx + 100, len(df))):
        row = df.iloc[i]
        
        if row['low'] <= stop_loss:
            result['outcome'] = 'LOSS'
            result['exit_time'] = row['timestamp']
            result['exit_price'] = stop_loss
            result['pnl'] = (stop_loss - entry_price) / entry_price * 100
            break
        
        if row['high'] >= take_profit:
            result['outcome'] = 'WIN'
            result['exit_time'] = row['timestamp']
            result['exit_price'] = take_profit
            result['pnl'] = (take_profit - entry_price) / entry_price * 100
            break
    
    risk = entry_price - stop_loss
    reward = take_profit - entry_price
    if risk > 0:
        result['risk_reward'] = reward / risk
    
    return result

def create_trade_visualization(df, trade, filename="link_trade_example.png"):
    """Создает визуализацию сделки"""
    # Определяем диапазон для графика
    entry_idx = trade['pattern_points']['entry_point']['index']
    start_idx = max(0, entry_idx - 50)
    end_idx = min(len(df), entry_idx + 100)
    
    # Создаем график
    fig, ax = plt.subplots(figsize=(15, 8))
    
    # Данные для графика
    plot_df = df.iloc[start_idx:end_idx]
    
    # График свечей
    ax.plot(plot_df['timestamp'], plot_df['close'], 'b-', linewidth=1, alpha=0.7, label='Цена закрытия')
    
    # Отмечаем точки паттерна
    points = trade['pattern_points']
    
    # Точки паттерна
    ax.scatter(points['first_peak']['timestamp'], points['first_peak']['price'], 
               color='red', s=100, marker='^', label='Первый пик', zorder=5)
    ax.scatter(points['low']['timestamp'], points['low']['price'], 
               color='green', s=100, marker='v', label='Дно', zorder=5)
    ax.scatter(points['second_peak']['timestamp'], points['second_peak']['price'], 
               color='orange', s=100, marker='^', label='Второй пик', zorder=5)
    ax.scatter(points['main_peak']['timestamp'], points['main_peak']['price'], 
               color='purple', s=100, marker='^', label='Главная вершина', zorder=5)
    ax.scatter(points['entry_point']['timestamp'], points['entry_point']['price'], 
               color='blue', s=100, marker='o', label='Точка входа', zorder=5)
    
    # Линии паттерна
    ax.plot([points['first_peak']['timestamp'], points['low']['timestamp']], 
            [points['first_peak']['price'], points['low']['price']], 'r--', alpha=0.7)
    ax.plot([points['low']['timestamp'], points['second_peak']['timestamp']], 
            [points['low']['price'], points['second_peak']['price']], 'g--', alpha=0.7)
    ax.plot([points['second_peak']['timestamp'], points['main_peak']['timestamp']], 
            [points['second_peak']['price'], points['main_peak']['price']], 'orange', alpha=0.7)
    ax.plot([points['main_peak']['timestamp'], points['entry_point']['timestamp']], 
            [points['main_peak']['price'], points['entry_point']['price']], 'purple', alpha=0.7)
    
    # Уровни входа, стоп-лосса и тейк-профита
    ax.axhline(y=trade['entry_price'], color='blue', linestyle='-', alpha=0.5, label=f'Вход: ${trade["entry_price"]:.4f}')
    ax.axhline(y=trade['stop_loss'], color='red', linestyle='--', alpha=0.5, label=f'SL: ${trade["stop_loss"]:.4f}')
    ax.axhline(y=trade['take_profit'], color='green', linestyle='--', alpha=0.5, label=f'TP: ${trade["take_profit"]:.4f}')
    
    # Отмечаем результат сделки
    if trade['outcome']:
        ax.scatter(trade['exit_time'], trade['exit_price'], 
                   color='gold' if trade['outcome'] == 'WIN' else 'red', 
                   s=150, marker='*', label=f'Выход ({trade["outcome"]})', zorder=6)
    
    # Настройка графика
    ax.set_title(f'Пример сделки по LINK (Февраль 2025)\nРезультат: {trade["outcome"]} | P&L: {trade["pnl"]:.2f}% | R:R = 1:{trade["risk_reward"]:.2f}', 
                 fontsize=14, fontweight='bold')
    ax.set_xlabel('Время')
    ax.set_ylabel('Цена ($)')
    ax.legend(loc='upper left')
    ax.grid(True, alpha=0.3)
    
    # Форматирование оси времени
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
    ax.xaxis.set_major_locator(mdates.MinuteLocator(interval=5))
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"📊 График сохранен: {filename}")

def print_detailed_trade_info(trade):
    """Выводит детальную информацию о сделке"""
    print("\n" + "="*80)
    print("📈 ДЕТАЛЬНЫЙ АНАЛИЗ СДЕЛКИ ПО LINK (ФЕВРАЛЬ 2025)")
    print("="*80)
    
    print(f"\n🕐 ВРЕМЯ И ЦЕНЫ:")
    print(f"   Вход: {trade['entry_time']} по цене ${trade['entry_price']:.4f}")
    print(f"   Стоп-лосс: ${trade['stop_loss']:.4f}")
    print(f"   Тейк-профит: ${trade['take_profit']:.4f}")
    
    if trade['risk_reward']:
        print(f"   Риск-ревард: 1:{trade['risk_reward']:.2f}")
    
    print(f"\n📍 СТРУКТУРА ПАТТЕРНА:")
    points = trade['pattern_points']
    print(f"   1️⃣  Первый пик: {points['first_peak']['timestamp']} - ${points['first_peak']['price']:.4f}")
    print(f"   2️⃣  Дно: {points['low']['timestamp']} - ${points['low']['price']:.4f}")
    print(f"   3️⃣  Второй пик: {points['second_peak']['timestamp']} - ${points['second_peak']['price']:.4f}")
    print(f"   4️⃣  Главная вершина: {points['main_peak']['timestamp']} - ${points['main_peak']['price']:.4f}")
    print(f"   5️⃣  Точка входа: {points['entry_point']['timestamp']} - ${points['entry_point']['price']:.4f}")
    
    print(f"\n📊 РЕЗУЛЬТАТ:")
    if trade['outcome']:
        print(f"   Статус: {trade['outcome']}")
        print(f"   Время выхода: {trade['exit_time']}")
        print(f"   Цена выхода: ${trade['exit_price']:.4f}")
        print(f"   P&L: {trade['pnl']:.2f}%")
        
        # Анализ качества паттерна
        pattern = trade['pattern_points']
        height_ratio = pattern['pattern_height'] / pattern['low']['price'] * 100
        print(f"\n🔍 КАЧЕСТВО ПАТТЕРНА:")
        print(f"   Высота паттерна: {pattern['pattern_height']:.4f} ({height_ratio:.2f}%)")
        print(f"   Расстояние от входа до SL: {((trade['entry_price'] - trade['stop_loss']) / trade['entry_price'] * 100):.2f}%")
        print(f"   Расстояние от входа до TP: {((trade['take_profit'] - trade['entry_price']) / trade['entry_price'] * 100):.2f}%")
    else:
        print(f"   Статус: Сделка не завершена в анализируемом периоде")

def main():
    """Основная функция"""
    print("🔍 ДЕТАЛЬНЫЙ АНАЛИЗ ЛУЧШЕЙ СДЕЛКИ ПО LINK")
    print("="*60)
    
    # Загружаем данные
    df = load_and_analyze_best_trade()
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
    
    # Анализируем все сделки
    print("\n📊 Анализ сделок...")
    trades = []
    
    for pattern in patterns:
        trade = analyze_trade_result(df, pattern)
        trades.append(trade)
    
    # Находим лучшую сделку
    completed_trades = [t for t in trades if t['outcome']]
    if completed_trades:
        best_trade = max(completed_trades, key=lambda x: x['pnl'] if x['pnl'] else -999)
        
        # Выводим детальную информацию
        print_detailed_trade_info(best_trade)
        
        # Создаем визуализацию
        create_trade_visualization(df, best_trade)
        
        # Статистика
        wins = [t for t in completed_trades if t['outcome'] == 'WIN']
        losses = [t for t in completed_trades if t['outcome'] == 'LOSS']
        
        print(f"\n📈 ОБЩАЯ СТАТИСТИКА:")
        print(f"   Всего паттернов: {len(patterns)}")
        print(f"   Завершенных сделок: {len(completed_trades)}")
        print(f"   Прибыльных: {len(wins)}")
        print(f"   Убыточных: {len(losses)}")
        
        if completed_trades:
            win_rate = len(wins) / len(completed_trades) * 100
            print(f"   Винрейт: {win_rate:.1f}%")
            
            if wins:
                avg_win = np.mean([t['pnl'] for t in wins])
                print(f"   Средний выигрыш: {avg_win:.2f}%")
            
            if losses:
                avg_loss = np.mean([t['pnl'] for t in losses])
                print(f"   Средний проигрыш: {avg_loss:.2f}%")
    else:
        print("❌ Завершенные сделки не найдены")

if __name__ == "__main__":
    main()