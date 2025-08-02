#!/usr/bin/env python3
"""
Исправленный скрипт для конвертации данных LINK из формата Binance API
"""

import pandas as pd
import os
import glob
from datetime import datetime

def convert_link_data():
    """Конвертирует данные LINK в нужный формат"""
    
    data_path = "coins/link/data"
    
    # Находим все CSV файлы с данными LINK
    csv_files = glob.glob(f"{data_path}/LINKUSDT-5m-2025-07-*.csv")
    csv_files.sort()
    
    print(f"📁 Найдено {len(csv_files)} файлов с данными LINK")
    
    if not csv_files:
        print("❌ Файлы с данными LINK не найдены!")
        return
    
    # Объединяем все файлы
    all_data = []
    
    for file in csv_files:
        print(f"📊 Обрабатываю: {os.path.basename(file)}")
        try:
            # Читаем данные без заголовков (формат Binance API)
            df = pd.read_csv(file, header=None)
            
            # Проверяем количество колонок
            if len(df.columns) < 6:
                print(f"⚠️  Пропускаю {file} - недостаточно колонок")
                continue
            
            # Переименовываем колонки согласно формату Binance API
            # [timestamp, open, high, low, close, volume, close_time, quote_volume, trades, taker_buy_base, taker_buy_quote, ignore]
            df.columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume', 'close_time', 'quote_volume', 'trades', 'taker_buy_base', 'taker_buy_quote', 'ignore']
            
            # Оставляем только нужные колонки
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            
            # Конвертируем timestamp из миллисекунд в datetime
            # Используем более безопасный метод
            df['timestamp'] = pd.to_datetime(df['timestamp'].astype(float), unit='ms')
            
            all_data.append(df)
            
        except Exception as e:
            print(f"❌ Ошибка при обработке {file}: {e}")
            continue
    
    if not all_data:
        print("❌ Не удалось загрузить данные!")
        return
    
    # Объединяем все данные
    combined_df = pd.concat(all_data, ignore_index=True)
    
    # Сортируем по времени
    combined_df = combined_df.sort_values('timestamp').reset_index(drop=True)
    
    # Удаляем дубликаты
    combined_df = combined_df.drop_duplicates(subset=['timestamp']).reset_index(drop=True)
    
    # Сохраняем объединенный файл
    output_file = f"{data_path}/LINK_combined_july_2025.csv"
    combined_df.to_csv(output_file, index=False)
    
    print(f"\n✅ Объединено {len(combined_df)} свечей")
    print(f"📅 Период: {combined_df['timestamp'].min()} - {combined_df['timestamp'].max()}")
    print(f"💾 Сохранено в: {output_file}")
    
    # Показываем первые несколько строк для проверки
    print(f"\n📋 Пример данных:")
    print(combined_df.head())
    
    return output_file

if __name__ == "__main__":
    convert_link_data() 