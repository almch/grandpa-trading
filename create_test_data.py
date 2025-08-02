"""
Создание тестовых данных с четким паттерном двойной вершины
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def create_test_data_with_double_top():
    """Создание тестовых данных с четким паттерном двойной вершины"""
    print("🎯 Создание тестовых данных с паттерном двойной вершины")
    print("="*60)
    
    # Создаем папку data если её нет
    if not os.path.exists("data"):
        os.makedirs("data")
    
    # Параметры тестового паттерна
    base_price = 3000.0  # Базовая цена ETH
    pattern_height = 100.0  # Высота паттерна
    
    # Создаем данные за 1 день (288 5-минутных свечей)
    start_date = datetime(2025, 7, 15, 0, 0, 0)
    candles = []
    
    # Генерируем данные с четким паттерном двойной вершины
    for i in range(288):
        timestamp = start_date + timedelta(minutes=i*5)
        
        # Создаем паттерн двойной вершины
        if i < 50:  # Первая часть - рост к первому пику
            price = base_price + (i * 2) + np.random.normal(0, 5)
        elif i < 80:  # Падение к дну
            price = (base_price + 100) - ((i - 50) * 3) + np.random.normal(0, 5)
        elif i < 120:  # Второй рост ко второму пику
            price = (base_price + 10) + ((i - 80) * 2.5) + np.random.normal(0, 5)
        elif i < 150:  # Падение после второго пика
            price = (base_price + 100) - ((i - 120) * 2) + np.random.normal(0, 5)
        else:  # Продолжение тренда
            price = (base_price + 60) + ((i - 150) * 0.5) + np.random.normal(0, 5)
        
        # Генерируем OHLC
        open_price = price
        high_price = open_price + abs(np.random.normal(0, 8))
        low_price = open_price - abs(np.random.normal(0, 8))
        close_price = open_price + np.random.normal(0, 5)
        volume = np.random.uniform(500, 1500)
        
        candle = {
            'timestamp': timestamp,
            'open': open_price,
            'high': high_price,
            'low': low_price,
            'close': close_price,
            'volume': volume
        }
        
        candles.append(candle)
    
    # Сохраняем тестовые данные
    df = pd.DataFrame(candles)
    output_path = "data/test_double_top_pattern.csv"
    df.to_csv(output_path, index=False)
    
    print(f"✅ Создан тестовый файл: {output_path}")
    print(f"   Всего свечей: {len(candles)}")
    print(f"   Период: {candles[0]['timestamp']} - {candles[-1]['timestamp']}")
    print(f"   Цена: {candles[0]['open']:.2f} -> {candles[-1]['close']:.2f}")
    
    # Показываем ключевые точки паттерна
    print(f"\n📊 Ключевые точки паттерна:")
    print(f"   Первый пик (~50 свеча): {candles[50]['close']:.2f}")
    print(f"   Дно (~80 свеча): {candles[80]['close']:.2f}")
    print(f"   Второй пик (~120 свеча): {candles[120]['close']:.2f}")
    print(f"   Падение после второго пика (~150 свеча): {candles[150]['close']:.2f}")
    
    return output_path

def create_test_data_with_multiple_patterns():
    """Создание тестовых данных с несколькими паттернами"""
    print("\n🎯 Создание тестовых данных с множественными паттернами")
    print("="*60)
    
    # Создаем данные за 3 дня с несколькими паттернами
    start_date = datetime(2025, 7, 15, 0, 0, 0)
    candles = []
    
    # Генерируем данные с несколькими паттернами двойной вершины
    base_price = 3000.0
    
    for day in range(3):
        current_date = start_date + timedelta(days=day)
        
        for i in range(288):  # 24 часа * 12 (5-минутные свечи)
            timestamp = current_date + timedelta(minutes=i*5)
            
            # Создаем несколько паттернов в течение дня
            if i < 50:  # Первый паттерн
                price = base_price + (i * 1.5) + np.random.normal(0, 3)
            elif i < 100:  # Падение
                price = (base_price + 75) - ((i - 50) * 1.5) + np.random.normal(0, 3)
            elif i < 150:  # Второй паттерн
                price = (base_price + 25) + ((i - 100) * 1.8) + np.random.normal(0, 3)
            elif i < 200:  # Падение
                price = (base_price + 115) - ((i - 150) * 1.2) + np.random.normal(0, 3)
            elif i < 250:  # Третий паттерн
                price = (base_price + 55) + ((i - 200) * 1.6) + np.random.normal(0, 3)
            else:  # Финальное падение
                price = (base_price + 135) - ((i - 250) * 1.0) + np.random.normal(0, 3)
            
            # Генерируем OHLC
            open_price = price
            high_price = open_price + abs(np.random.normal(0, 6))
            low_price = open_price - abs(np.random.normal(0, 6))
            close_price = open_price + np.random.normal(0, 3)
            volume = np.random.uniform(800, 2000)
            
            candle = {
                'timestamp': timestamp,
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': volume
            }
            
            candles.append(candle)
            
            # Обновляем базовую цену для следующего дня
            if i == 287:
                base_price = close_price
    
    # Сохраняем тестовые данные
    df = pd.DataFrame(candles)
    output_path = "data/test_multiple_patterns.csv"
    df.to_csv(output_path, index=False)
    
    print(f"✅ Создан тестовый файл: {output_path}")
    print(f"   Всего свечей: {len(candles)}")
    print(f"   Период: {candles[0]['timestamp']} - {candles[-1]['timestamp']}")
    print(f"   Цена: {candles[0]['open']:.2f} -> {candles[-1]['close']:.2f}")
    
    return output_path

def test_pattern_detection():
    """Тестирование обнаружения паттернов на созданных данных"""
    print("\n🧪 Тестирование обнаружения паттернов")
    print("="*50)
    
    from data_loader import DataLoader
    from strategy import TradingStrategy
    from config import STRATEGY_CONFIG
    
    # Инициализация
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    
    # Тестируем первый файл
    test_file = "data/test_double_top_pattern.csv"
    if os.path.exists(test_file):
        print(f"📊 Тестирование файла: {test_file}")
        
        candles = data_loader.load_from_csv(test_file)
        data_loader.candles = candles
        
        print(f"   Загружено свечей: {len(candles)}")
        
        # Получаем 5-минутные данные
        tf_candles = data_loader.get_timeframe_data('5m')
        print(f"   5-минутных свечей: {len(tf_candles)}")
        
        # Находим точки свинга
        swing_points = data_loader.find_swing_points(tf_candles, window=3)
        print(f"   Найдено точек свинга: {len(swing_points)}")
        
        # Обнаруживаем паттерны
        w_patterns = strategy.detect_w_pattern(tf_candles, swing_points)
        print(f"   Найдено паттернов: {len(w_patterns)}")
        
        # Генерируем сигналы
        signals = []
        for pattern in w_patterns:
            if pattern.is_valid(STRATEGY_CONFIG):
                current_price = tf_candles[-1].close
                signal = strategy.generate_trade_signal(pattern, current_price, '5m')
                if signal:
                    signals.append(signal)
        
        print(f"   Сгенерировано сигналов: {len(signals)}")
        
        if signals:
            print(f"   🎯 ПЕРВЫЙ СИГНАЛ:")
            signal = signals[0]
            print(f"      Вход: {signal.entry_price:.2f}")
            print(f"      SL: {signal.stop_loss:.2f}")
            print(f"      TP: {signal.take_profit:.2f}")
            print(f"      Тип: {signal.signal_type.value}")
    
    # Тестируем второй файл
    test_file2 = "data/test_multiple_patterns.csv"
    if os.path.exists(test_file2):
        print(f"\n📊 Тестирование файла: {test_file2}")
        
        candles = data_loader.load_from_csv(test_file2)
        data_loader.candles = candles
        
        print(f"   Загружено свечей: {len(candles)}")
        
        # Получаем 5-минутные данные
        tf_candles = data_loader.get_timeframe_data('5m')
        print(f"   5-минутных свечей: {len(tf_candles)}")
        
        # Находим точки свинга
        swing_points = data_loader.find_swing_points(tf_candles, window=3)
        print(f"   Найдено точек свинга: {len(swing_points)}")
        
        # Обнаруживаем паттерны
        w_patterns = strategy.detect_w_pattern(tf_candles, swing_points)
        print(f"   Найдено паттернов: {len(w_patterns)}")
        
        # Генерируем сигналы
        signals = []
        for pattern in w_patterns:
            if pattern.is_valid(STRATEGY_CONFIG):
                current_price = tf_candles[-1].close
                signal = strategy.generate_trade_signal(pattern, current_price, '5m')
                if signal:
                    signals.append(signal)
        
        print(f"   Сгенерировано сигналов: {len(signals)}")
        
        if signals:
            print(f"   🎯 ПЕРВЫЙ СИГНАЛ:")
            signal = signals[0]
            print(f"      Вход: {signal.entry_price:.2f}")
            print(f"      SL: {signal.stop_loss:.2f}")
            print(f"      TP: {signal.take_profit:.2f}")
            print(f"      Тип: {signal.signal_type.value}")

if __name__ == "__main__":
    # Создаем тестовые данные
    create_test_data_with_double_top()
    create_test_data_with_multiple_patterns()
    
    # Тестируем обнаружение паттернов
    test_pattern_detection()
    
    print(f"\n✅ Тестовые данные созданы и протестированы!")
    print(f"📁 Файлы сохранены в папке data/")
    print(f"🧪 Запустите: python3 debug_5m.py для тестирования на реальных данных") 