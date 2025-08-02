#!/usr/bin/env python3
"""
Скрипт для объединения всех CSV файлов LINK за июль
"""

import pandas as pd
import os
import glob

def combine_link_data():
    """Объединяет все CSV файлы LINK за июль"""
    
    data_path = "coins/link/data"
    
    # Находим все CSV файлы с данными LINK
    csv_files = glob.glob(f"{data_path}/LINKUSDT-5m-2025-07-*.csv")
    csv_files.sort()  # Сортируем по дате
    
    print(f"📁 Найдено {len(csv_files)} файлов с данными LINK")
    
    if not csv_files:
        print("❌ Файлы с данными LINK не найдены!")
        return
    
    # Объединяем все файлы
    all_data = []
    
    for file in csv_files:
        print(f"📊 Обрабатываю: {os.path.basename(file)}")
        try:
            df = pd.read_csv(file)
            
            # Проверяем наличие необходимых колонок
            required_columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
            if not all(col in df.columns for col in required_columns):
                print(f"⚠️  Пропускаю {file} - отсутствуют необходимые колонки")
                continue
            
            # Конвертируем timestamp
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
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
    
    return output_file

if __name__ == "__main__":
    combine_link_data() 