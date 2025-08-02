"""
Отладочный скрипт для 5-минутного таймфрейма
"""

import pandas as pd
from datetime import datetime
from data_loader import DataLoader
from strategy import TradingStrategy
from config import STRATEGY_CONFIG
import os

def debug_5m_strategy():
    """Отладка стратегии на 5-минутном таймфрейме"""
    print("🔍 Отладка стратегии на 5-минутном таймфрейме")
    print("="*60)
    
    # Инициализация
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    
    # Выбираем тестовые данные
    test_files = [
        "data/test_double_top_pattern.csv",
        "data/test_multiple_patterns.csv",
        "data/ETH_combined_july_2025.csv"
    ]
    
    for test_file in test_files:
        if not os.path.exists(test_file):
            continue
            
        print(f"\n📊 Анализ файла: {test_file}")
        print("-" * 50)
        
        # Загружаем данные
        candles = data_loader.load_from_csv(test_file)
        data_loader.candles = candles
        
        print(f"📊 Загружено {len(candles)} свечей")
        print(f"Период: {candles[0].timestamp} - {candles[-1].timestamp}")
        
        # Получаем данные для 5-минутного таймфрейма
        tf_candles = data_loader.get_timeframe_data('5m')
        print(f"📈 5-минутных свечей: {len(tf_candles)}")
        
        if len(tf_candles) < 50:
            print("❌ Недостаточно данных для анализа")
            continue
        
        # Находим точки свинга
        swing_points = data_loader.find_swing_points(tf_candles, window=3)
        print(f"🎯 Найдено точек свинга: {len(swing_points)}")
        
        # Разбиваем по типам
        highs = [sp for sp in swing_points if sp['type'] == 'high']
        lows = [sp for sp in swing_points if sp['type'] == 'low']
        print(f"  Пиков (high): {len(highs)}")
        print(f"  Днов (low): {len(lows)}")
        
        # Обнаруживаем паттерны
        print(f"🔍 Поиск паттернов двойной вершины...")
        w_patterns = strategy.detect_w_pattern(tf_candles, swing_points)
        print(f"✅ Найдено паттернов: {len(w_patterns)}")
        
        # Генерируем сигналы
        signals = []
        for pattern in w_patterns:
            if pattern.is_valid(STRATEGY_CONFIG):
                current_price = tf_candles[-1].close
                signal = strategy.generate_trade_signal(pattern, current_price, '5m')
                if signal:
                    signals.append(signal)
        
        print(f"🎯 Сгенерировано сигналов: {len(signals)}")
        
        if signals:
            print(f"\n🎯 ДЕТАЛИ СИГНАЛОВ:")
            for i, signal in enumerate(signals[:3]):  # Показываем первые 3
                print(f"  {i+1}. {signal.timestamp.strftime('%Y-%m-%d %H:%M')}")
                print(f"     Вход: {signal.entry_price:.2f}")
                print(f"     SL: {signal.stop_loss:.2f}")
                print(f"     TP: {signal.take_profit:.2f}")
                print(f"     Уверенность: {signal.confidence:.2f}")
                print(f"     Тип: {signal.signal_type.value}")
        
        # Статистика
        valid_patterns = [p for p in w_patterns if p.is_valid(STRATEGY_CONFIG)]
        print(f"\n📊 СТАТИСТИКА:")
        print(f"  Всего паттернов: {len(w_patterns)}")
        print(f"  Валидных паттернов: {len(valid_patterns)}")
        print(f"  Сгенерированных сигналов: {len(signals)}")
        
        if len(signals) > 0:
            print(f"  ✅ УСПЕШНЫЙ ТЕСТ!")
        else:
            print(f"  ⚠️ Сигналы не найдены")

if __name__ == "__main__":
    debug_5m_strategy() 