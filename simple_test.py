#!/usr/bin/env python3
"""
Простой тест с минимальными условиями
"""

import sys
import os
from datetime import datetime

from data_loader import DataLoader
from strategy import TradingStrategy
from config import STRATEGY_CONFIG

def simple_test():
    """Простой тест с минимальными условиями"""
    print("🧪 ПРОСТОЙ ТЕСТ С МИНИМАЛЬНЫМИ УСЛОВИЯМИ")
    print("="*50)
    
    # Инициализация компонентов
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    
    # Тестируем на данных с четким паттерном двойной вершины
    test_file = "data/test_double_top_clear.csv"
    candles = data_loader.load_from_csv(test_file)
    
    if not candles:
        print("❌ Ошибка загрузки тестовых данных")
        return
    
    print(f"✅ Загружено {len(candles)} тестовых свечей")
    
    # Находим точки свинга
    swing_points = data_loader.find_swing_points(candles, window=3)
    print(f"Найдено точек свинга: {len(swing_points)}")
    
    # Обнаруживаем паттерны
    w_patterns = strategy.detect_w_pattern(candles, swing_points)
    print(f"Найдено паттернов двойной вершины: {len(w_patterns)}")
    
    # Анализируем каждый паттерн с минимальными условиями
    current_price = candles[-1].close
    print(f"\nТекущая цена: {current_price:.2f}")
    
    signals_found = 0
    
    for i, pattern in enumerate(w_patterns):
        # Вычисляем уровни Фибоначчи
        fib_levels = strategy.calculate_fibonacci_levels(pattern)
        entry_price = fib_levels['0.382']
        
        # Минимальные условия: только прорыв линии шеи и уверенность
        neckline_breakdown = current_price < pattern.neckline_high.price
        min_confidence = 0.3  # Очень низкий порог
        confidence_ok = pattern.confidence >= min_confidence
        
        if neckline_breakdown and confidence_ok:
            signals_found += 1
            print(f"\n🎯 НАЙДЕН СИГНАЛ #{signals_found}:")
            print(f"  Паттерн {i+1}:")
            print(f"    Первая вершина: {pattern.first_bottom.price:.2f}")
            print(f"    Линия шеи: {pattern.neckline_high.price:.2f}")
            print(f"    Вторая вершина: {pattern.second_bottom.price:.2f}")
            print(f"    Уверенность: {pattern.confidence:.2f}")
            print(f"    Цена входа: {entry_price:.2f}")
            print(f"    Прорыв линии шеи: {neckline_breakdown}")
            print(f"    Уверенность OK: {confidence_ok}")
    
    print(f"\n📊 ИТОГИ ПРОСТОГО ТЕСТА:")
    print(f"  Всего паттернов: {len(w_patterns)}")
    print(f"  Найдено сигналов: {signals_found}")
    
    if signals_found > 0:
        print("✅ Алгоритм работает! Найдены сигналы с минимальными условиями.")
    else:
        print("❌ Даже с минимальными условиями сигналы не найдены.")
        print("Возможно, проблема в логике обнаружения паттернов.")

if __name__ == "__main__":
    simple_test() 