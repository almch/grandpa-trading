#!/usr/bin/env python3
"""
Тестовый скрипт для проверки стратегии на тестовых данных
"""

import sys
import os
from datetime import datetime

from data_loader import DataLoader
from strategy import TradingStrategy
from backtester import Backtester
from config import STRATEGY_CONFIG, BACKTEST_CONFIG

def test_with_test_data():
    """Тестирование стратегии на тестовых данных"""
    print("🧪 Тестирование стратегии на тестовых данных")
    print("="*50)
    
    # Инициализация компонентов
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    backtester = Backtester(strategy, BACKTEST_CONFIG)
    
    # Тестируем на данных с четким паттерном двойной вершины
    test_file = "data/test_double_top_clear.csv"
    
    if not os.path.exists(test_file):
        print(f"❌ Тестовый файл {test_file} не найден")
        return
    
    print(f"📊 Загрузка тестовых данных из {test_file}")
    candles = data_loader.load_from_csv(test_file)
    
    if not candles:
        print("❌ Ошибка загрузки тестовых данных")
        return
    
    print(f"✅ Загружено {len(candles)} тестовых свечей")
    print(f"Период: {candles[0].timestamp} - {candles[-1].timestamp}")
    
    # Анализируем данные напрямую
    print("\n🔍 Прямой анализ данных...")
    
    # Находим точки свинга
    swing_points = data_loader.find_swing_points(candles, window=3)
    print(f"Найдено точек свинга: {len(swing_points)}")
    
    # Выводим первые несколько точек свинга
    for i, sp in enumerate(swing_points[:15]):
        print(f"  {i+1}. {sp['timestamp']} - {sp['type']} - {sp['price']:.2f}")
    
    # Обнаруживаем паттерны
    w_patterns = strategy.detect_w_pattern(candles, swing_points)
    print(f"Найдено паттернов двойной вершины: {len(w_patterns)}")
    
    # Выводим информацию о найденных паттернах
    for i, pattern in enumerate(w_patterns[:10]):  # Показываем первые 10
        print(f"\nПаттерн {i+1}:")
        print(f"  Первая вершина: {pattern.first_bottom.timestamp} - {pattern.first_bottom.price:.2f}")
        print(f"  Линия шеи: {pattern.neckline_high.timestamp} - {pattern.neckline_high.price:.2f}")
        print(f"  Вторая вершина: {pattern.second_bottom.timestamp} - {pattern.second_bottom.price:.2f}")
        print(f"  Высота паттерна: {pattern.pattern_height:.2f}")
        print(f"  Уверенность: {pattern.confidence:.2f}")
    
    # Генерируем сигналы
    print("\n📈 Генерация торговых сигналов...")
    signals = []
    
    for i, pattern in enumerate(w_patterns):
        current_price = candles[-1].close
        signal = strategy.generate_trade_signal(pattern, current_price, "5m")
        
        if signal:
            signals.append(signal)
            print(f"  Сигнал {i+1}:")
            print(f"    Вход: {signal.entry_price:.2f}")
            print(f"    SL: {signal.stop_loss:.2f}")
            print(f"    TP: {signal.take_profit:.2f}")
            print(f"    Уверенность: {signal.confidence:.2f}")
    
    print(f"\n✅ Найдено {len(signals)} торговых сигналов")
    
    # Запускаем бектестинг
    if signals:
        print("\n🔍 Запуск бектестинга...")
        results = backtester.run_backtest(candles, data_loader)
        backtester.print_results(results)
    else:
        print("\n❌ Торговые сигналы не найдены")
        
        # Дополнительный анализ
        print("\n🔍 Дополнительный анализ:")
        current_price = candles[-1].close
        print(f"Текущая цена: {current_price:.2f}")
        
        # Проверяем последние паттерны
        for i, pattern in enumerate(w_patterns[-5:]):
            print(f"\nПоследний паттерн {i+1}:")
            print(f"  Линия шеи: {pattern.neckline_high.price:.2f}")
            print(f"  Прорыв вниз: {current_price < pattern.neckline_high.price}")
            print(f"  Уверенность: {pattern.confidence:.2f}")

if __name__ == "__main__":
    test_with_test_data() 