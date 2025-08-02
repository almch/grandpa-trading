#!/usr/bin/env python3
"""
Отладочный скрипт для детального анализа условий входа
"""

import sys
import os
from datetime import datetime

from data_loader import DataLoader
from strategy import TradingStrategy
from config import STRATEGY_CONFIG

def debug_entry_conditions():
    """Детальный анализ условий входа"""
    print("🔍 Детальный анализ условий входа")
    print("="*50)
    
    # Инициализация компонентов
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    
    # Загружаем тестовые данные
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
    
    # Анализируем каждый паттерн
    current_price = candles[-1].close
    print(f"\nТекущая цена: {current_price:.2f}")
    
    # Анализируем последние 5 паттернов
    for i, pattern in enumerate(w_patterns[-5:]):
        print(f"\n--- Паттерн {len(w_patterns)-4+i} ---")
        print(f"Первая вершина: {pattern.first_bottom.price:.2f}")
        print(f"Линия шеи: {pattern.neckline_high.price:.2f}")
        print(f"Вторая вершина: {pattern.second_bottom.price:.2f}")
        print(f"Уверенность: {pattern.confidence:.2f}")
        
        # Вычисляем уровни Фибоначчи
        fib_levels = strategy.calculate_fibonacci_levels(pattern)
        print(f"Уровни Фибоначчи:")
        for level, price in fib_levels.items():
            print(f"  {level}: {price:.2f}")
        
        # Проверяем условия входа
        entry_price = fib_levels['0.382']
        stop_loss = fib_levels['0.0']
        take_profit = fib_levels['0.764']
        
        print(f"\nУсловия входа:")
        print(f"  Цена входа: {entry_price:.2f}")
        print(f"  Стоп-лосс: {stop_loss:.2f}")
        print(f"  Тейк-профит: {take_profit:.2f}")
        
        # Проверяем каждое условие отдельно
        neckline_breakdown = current_price < pattern.neckline_high.price
        price_tolerance = pattern.neckline_high.price * 0.02
        near_entry_level = abs(current_price - entry_price) <= price_tolerance
        min_confidence = 0.5
        confidence_ok = pattern.confidence >= min_confidence
        
        print(f"\nПроверка условий:")
        print(f"  Прорыв линии шеи вниз: {neckline_breakdown} (текущая цена {current_price:.2f} < {pattern.neckline_high.price:.2f})")
        print(f"  Близость к уровню входа: {near_entry_level} (разница: {abs(current_price - entry_price):.2f}, толерантность: {price_tolerance:.2f})")
        print(f"  Минимальная уверенность: {confidence_ok} (уверенность: {pattern.confidence:.2f}, минимум: {min_confidence})")
        
        # Итоговое решение
        all_conditions = neckline_breakdown and near_entry_level and confidence_ok
        print(f"  ВСЕ УСЛОВИЯ ВЫПОЛНЕНЫ: {all_conditions}")
        
        if all_conditions:
            print("✅ СИГНАЛ ГЕНЕРИРУЕТСЯ!")
        else:
            print("❌ СИГНАЛ НЕ ГЕНЕРИРУЕТСЯ")
    
    # Попробуем смягчить условия
    print(f"\n{'='*50}")
    print("🔧 АНАЛИЗ СМЯГЧЕННЫХ УСЛОВИЙ")
    print("="*50)
    
    for i, pattern in enumerate(w_patterns[-3:]):
        print(f"\n--- Паттерн {len(w_patterns)-2+i} (смягченные условия) ---")
        
        # Вычисляем уровни Фибоначчи
        fib_levels = strategy.calculate_fibonacci_levels(pattern)
        entry_price = fib_levels['0.382']
        
        # Смягченные условия
        neckline_breakdown = current_price < pattern.neckline_high.price * 1.01  # +1% толерантность
        price_tolerance = pattern.neckline_high.price * 0.05  # 5% толерантность
        near_entry_level = abs(current_price - entry_price) <= price_tolerance
        min_confidence = 0.3  # Снижаем требования к уверенности
        confidence_ok = pattern.confidence >= min_confidence
        
        print(f"  Прорыв линии шеи (смягченный): {neckline_breakdown}")
        print(f"  Близость к уровню входа (5%): {near_entry_level}")
        print(f"  Минимальная уверенность (0.3): {confidence_ok}")
        
        all_conditions = neckline_breakdown and near_entry_level and confidence_ok
        print(f"  ВСЕ СМЯГЧЕННЫЕ УСЛОВИЯ: {all_conditions}")
        
        if all_conditions:
            print("✅ СИГНАЛ ГЕНЕРИРУЕТСЯ (смягченные условия)!")

if __name__ == "__main__":
    debug_entry_conditions() 