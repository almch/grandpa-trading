#!/usr/bin/env python3
"""
Тестирование исправленного алгоритма бычьего паттерна на реальных данных ETH
"""

import sys
import os
from datetime import datetime

from data_loader import DataLoader
from strategy import TradingStrategy
from config import STRATEGY_CONFIG

def test_bullish_strategy_real():
    """Тестирование бычьей стратегии на реальных данных ETH"""
    print("🚀 ТЕСТИРОВАНИЕ БЫЧЬЕЙ СТРАТЕГИИ НА ETH")
    print("="*50)
    
    # Инициализация компонентов
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    
    # Загружаем реальные данные ETH
    test_file = "data/ETH_combined_july_2025.csv"
    candles = data_loader.load_from_csv(test_file)
    
    if not candles:
        print("❌ Ошибка загрузки данных ETH")
        return
    
    print(f"✅ Загружено {len(candles)} свечей ETH")
    print(f"Период: {candles[0].timestamp} - {candles[-1].timestamp}")
    
    # Находим точки свинга
    swing_points = data_loader.find_swing_points(candles, window=3)
    print(f"Найдено точек свинга: {len(swing_points)}")
    
    # Обнаруживаем бычьи паттерны
    w_patterns = strategy.detect_w_pattern(candles, swing_points)
    print(f"\nНайдено бычьих паттернов: {len(w_patterns)}")
    
    # Анализируем каждый паттерн
    current_price = candles[-1].close
    print(f"\nТекущая цена: {current_price:.2f}")
    
    signals_found = 0
    
    for i, pattern in enumerate(w_patterns):
        fib_levels = strategy.calculate_fibonacci_levels(pattern)
        entry_price = fib_levels['0.382']
        stop_loss = fib_levels['0.0']
        take_profit = fib_levels['0.764']
        
        price_tolerance = entry_price * 0.05
        near_entry_level = abs(current_price - entry_price) <= price_tolerance
        above_stop_loss = current_price > pattern.neckline_price
        min_confidence = 0.4
        confidence_ok = pattern.confidence >= min_confidence
        max_distance = entry_price * 0.15
        not_too_far = abs(current_price - entry_price) <= max_distance
        
        all_conditions = (near_entry_level and above_stop_loss and 
                         confidence_ok and not_too_far)
        
        if all_conditions:
            signals_found += 1
            print(f"\n--- СИГНАЛ {signals_found} ---")
            print(f"  Вход: {entry_price:.2f}")
            print(f"  SL: {stop_loss:.2f}")
            print(f"  TP: {take_profit:.2f}")
            print(f"  Уверенность: {pattern.confidence:.2f}")
            print(f"  Период: {pattern.first_bottom.timestamp} - {pattern.entry_point.timestamp}")
    
    print(f"\n📊 ИТОГИ ТЕСТА НА ETH:")
    print(f"  Всего паттернов: {len(w_patterns)}")
    print(f"  Найдено сигналов: {signals_found}")
    
    if signals_found > 0:
        print("✅ Алгоритм работает на реальных данных ETH!")
    else:
        print("❌ Сигналы не найдены. Возможно, стоит скорректировать параметры.")

if __name__ == "__main__":
    test_bullish_strategy_real() 