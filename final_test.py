#!/usr/bin/env python3
"""
Финальный тест стратегии с правильными условиями входа
"""

import sys
import os
from datetime import datetime

from data_loader import DataLoader
from strategy import TradingStrategy
from backtester import Backtester
from config import STRATEGY_CONFIG, BACKTEST_CONFIG

def final_test():
    """Финальный тест стратегии"""
    print("🎯 ФИНАЛЬНЫЙ ТЕСТ СТРАТЕГИИ")
    print("="*50)
    
    # Инициализация компонентов
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    backtester = Backtester(strategy, BACKTEST_CONFIG)
    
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
    
    # Анализируем каждый паттерн с новыми условиями
    current_price = candles[-1].close
    print(f"\nТекущая цена: {current_price:.2f}")
    
    signals_found = 0
    
    for i, pattern in enumerate(w_patterns):
        # Вычисляем уровни Фибоначчи
        fib_levels = strategy.calculate_fibonacci_levels(pattern)
        entry_price = fib_levels['0.382']
        stop_loss = fib_levels['0.0']
        take_profit = fib_levels['0.764']
        
        # Проверяем новые условия входа
        neckline_breakdown = current_price < pattern.neckline_high.price
        price_tolerance = entry_price * 0.10  # 10% толерантность
        near_entry_level = abs(current_price - entry_price) <= price_tolerance
        min_confidence = 0.4
        confidence_ok = pattern.confidence >= min_confidence
        below_second_peak = current_price < pattern.second_bottom.price
        
        all_conditions = (neckline_breakdown and near_entry_level and 
                         confidence_ok and below_second_peak)
        
        if all_conditions:
            signals_found += 1
            print(f"\n🎯 НАЙДЕН СИГНАЛ #{signals_found}:")
            print(f"  Паттерн {i+1}:")
            print(f"    Первая вершина: {pattern.first_bottom.price:.2f}")
            print(f"    Линия шеи: {pattern.neckline_high.price:.2f}")
            print(f"    Вторая вершина: {pattern.second_bottom.price:.2f}")
            print(f"    Уверенность: {pattern.confidence:.2f}")
            print(f"    Цена входа: {entry_price:.2f}")
            print(f"    Стоп-лосс: {stop_loss:.2f}")
            print(f"    Тейк-профит: {take_profit:.2f}")
            
            # Генерируем сигнал
            signal = strategy.generate_trade_signal(pattern, current_price, "5m")
            if signal:
                print(f"    ✅ Сигнал сгенерирован!")
                print(f"    Тип: {signal.signal_type}")
                print(f"    Время: {signal.timestamp}")
    
    print(f"\n📊 ИТОГИ ТЕСТИРОВАНИЯ:")
    print(f"  Всего паттернов: {len(w_patterns)}")
    print(f"  Найдено сигналов: {signals_found}")
    
    if signals_found > 0:
        print("\n🔍 Запуск бектестинга...")
        results = backtester.run_backtest(candles, data_loader)
        backtester.print_results(results)
    else:
        print("\n❌ Торговые сигналы не найдены")
        print("\n🔍 Анализ причин:")
        print("  - Возможно, цена слишком далеко ушла от точек входа")
        print("  - Возможно, условия входа слишком строгие")
        print("  - Возможно, нужно протестировать на других данных")

if __name__ == "__main__":
    final_test() 