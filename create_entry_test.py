#!/usr/bin/env python3
"""
Создание тестовых данных с правильной точкой входа для стратегии
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def create_entry_test_data():
    """Создание тестовых данных с правильной точкой входа"""
    
    # Создаем временные метки (5-минутные свечи за 1 день)
    start_date = datetime(2025, 7, 15, 0, 0, 0)
    timestamps = []
    
    for hour in range(24):
        for minute in range(0, 60, 5):
            timestamp = start_date + timedelta(hours=hour, minutes=minute)
            timestamps.append(timestamp)
    
    # Создаем цены с паттерном двойной вершины и правильной точкой входа
    prices = []
    base_price = 3000.0
    
    for i, timestamp in enumerate(timestamps):
        # Создаем паттерн двойной вершины
        if i < 50:  # Первый подъем
            price = base_price + i * 3 + np.random.normal(0, 5)
        elif i < 80:  # Первое падение (линия шеи)
            price = base_price + 150 - (i - 50) * 2 + np.random.normal(0, 5)
        elif i < 120:  # Второй подъем (вторая вершина)
            price = base_price + 50 + (i - 80) * 2 + np.random.normal(0, 5)
        elif i < 150:  # Падение к точке входа (38.2% Фибоначчи)
            # Вычисляем уровень входа примерно на 38.2% от высоты паттерна
            pattern_height = 100  # Примерная высота паттерна
            entry_level = base_price + 150 - pattern_height * 0.382
            price = entry_level + (i - 120) * 0.5 + np.random.normal(0, 3)
        else:  # Небольшое движение после точки входа
            price = base_price + 50 - (i - 150) * 0.2 + np.random.normal(0, 2)
        
        # Создаем свечу
        open_price = price
        high_price = price + abs(np.random.normal(0, 8))
        low_price = price - abs(np.random.normal(0, 8))
        close_price = price + np.random.normal(0, 3)
        volume = np.random.uniform(800, 2500)
        
        prices.append({
            'timestamp': timestamp,
            'open': open_price,
            'high': high_price,
            'low': low_price,
            'close': close_price,
            'volume': volume
        })
    
    # Создаем DataFrame
    df = pd.DataFrame(prices)
    
    # Сохраняем в CSV
    output_file = "data/test_entry_point.csv"
    df.to_csv(output_file, index=False)
    
    print(f"✅ Создан файл с правильной точкой входа: {output_file}")
    print(f"📊 Количество свечей: {len(df)}")
    print(f"📈 Период: {df['timestamp'].min()} - {df['timestamp'].max()}")
    
    # Показываем ключевые точки паттерна
    print("\n🎯 Ключевые точки паттерна:")
    print(f"  Первая вершина (~свеча 50): {df.iloc[50]['close']:.2f}")
    print(f"  Линия шеи (~свеча 80): {df.iloc[80]['close']:.2f}")
    print(f"  Вторая вершина (~свеча 120): {df.iloc[120]['close']:.2f}")
    print(f"  Точка входа (~свеча 150): {df.iloc[150]['close']:.2f}")
    print(f"  Конечная цена: {df.iloc[-1]['close']:.2f}")
    
    return output_file

if __name__ == "__main__":
    create_entry_test_data() 