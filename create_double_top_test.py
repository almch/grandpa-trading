#!/usr/bin/env python3
"""
Создание тестовых данных с четким паттерном двойной вершины
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def create_double_top_test_data():
    """Создание тестовых данных с паттерном двойной вершины"""
    
    # Создаем временные метки (5-минутные свечи за 2 дня)
    start_date = datetime(2025, 7, 15, 0, 0, 0)
    timestamps = []
    
    for day in range(2):
        for hour in range(24):
            for minute in range(0, 60, 5):
                timestamp = start_date + timedelta(days=day, hours=hour, minutes=minute)
                timestamps.append(timestamp)
    
    # Создаем цены с паттерном двойной вершины
    prices = []
    base_price = 3000.0
    
    for i, timestamp in enumerate(timestamps):
        # Создаем паттерн двойной вершины
        if i < 100:  # Первый подъем
            price = base_price + i * 2 + np.random.normal(0, 5)
        elif i < 150:  # Первое падение (линия шеи)
            price = base_price + 200 - (i - 100) * 3 + np.random.normal(0, 5)
        elif i < 200:  # Второй подъем (вторая вершина)
            price = base_price + 50 + (i - 150) * 2 + np.random.normal(0, 5)
        elif i < 250:  # Падение после второй вершины
            price = base_price + 150 - (i - 200) * 4 + np.random.normal(0, 5)
        else:  # Продолжение падения
            price = base_price + 50 - (i - 250) * 2 + np.random.normal(0, 5)
        
        # Создаем свечу
        open_price = price
        high_price = price + abs(np.random.normal(0, 10))
        low_price = price - abs(np.random.normal(0, 10))
        close_price = price + np.random.normal(0, 5)
        volume = np.random.uniform(500, 2000)
        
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
    output_file = "data/test_double_top_clear.csv"
    df.to_csv(output_file, index=False)
    
    print(f"✅ Создан файл с четким паттерном двойной вершины: {output_file}")
    print(f"📊 Количество свечей: {len(df)}")
    print(f"📈 Период: {df['timestamp'].min()} - {df['timestamp'].max()}")
    
    # Показываем ключевые точки паттерна
    print("\n🎯 Ключевые точки паттерна:")
    print(f"  Первая вершина (~свеча 100): {df.iloc[100]['close']:.2f}")
    print(f"  Линия шеи (~свеча 150): {df.iloc[150]['close']:.2f}")
    print(f"  Вторая вершина (~свеча 200): {df.iloc[200]['close']:.2f}")
    print(f"  Конечная цена: {df.iloc[-1]['close']:.2f}")
    
    return output_file

if __name__ == "__main__":
    create_double_top_test_data() 