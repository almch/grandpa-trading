#!/usr/bin/env python3
"""
Скрипт для объединения всех февральских файлов SOL
"""

import pandas as pd
import os
import glob

def combine_february_sol_data():
    """Объединяет все февральские файлы SOL"""
    
    data_path = "coins/sol"
    
    # Находим все февральские CSV файлы
    csv_files = glob.glob(f"{data_path}/SOLUSDT-5m-2025-02-*.csv")
    csv_files.sort()
    
    print(f"📁 Найдено {len(csv_files)} февральских файлов SOL")
    
    if not csv_files:
        print("❌ Февральские файлы SOL не найдены!")
        return
    
    # Объединяем все файлы
    all_data = []
    
    for file in csv_files:
        print(f"📊 Обрабатываю: {os.path.basename(file)}")
        try:
            # Читаем данные без заголовков (формат Binance API)
            df = pd.read_csv(file, header=None)
            
            # Переименовываем колонки
            df.columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume', 
                         'close_time', 'quote_volume', 'trades', 'taker_buy_base', 
                         'taker_buy_quote', 'ignore']
            
            # Оставляем только нужные колонки
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            
            # Конвертируем timestamp из наносекунд в datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'].astype(float), unit='ns')
            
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
    output_file = f"{data_path}/data/SOL_combined_february_2025.csv"
    combined_df.to_csv(output_file, index=False)
    
    print(f"\n✅ Объединено {len(combined_df)} свечей")
    print(f"📅 Период: {combined_df['timestamp'].min()} - {combined_df['timestamp'].max()}")
    print(f"💾 Сохранено в: {output_file}")
    
    return output_file

if __name__ == "__main__":
    combine_february_sol_data() 