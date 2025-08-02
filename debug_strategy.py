"""
Отладочный скрипт для диагностики проблем с алгоритмом
"""

import pandas as pd
from datetime import datetime
from data_loader import DataLoader
from strategy import TradingStrategy
from config import STRATEGY_CONFIG

def debug_strategy():
    """Отладка стратегии"""
    print("🔍 Отладка торговой стратегии")
    print("="*50)
    
    # Инициализация
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    
    # Загружаем данные ETH
    eth_file = "data/ETH_combined_july_2025.csv"
    candles = data_loader.load_from_csv(eth_file)
    
    # Важно: устанавливаем candles в data_loader
    data_loader.candles = candles
    
    print(f"📊 Загружено {len(candles)} свечей ETH")
    print(f"Период: {candles[0].timestamp} - {candles[-1].timestamp}")
    
    # Анализируем каждый таймфрейм
    timeframes = ['1d', '4h', '5m']
    
    for timeframe in timeframes:
        print(f"\n📈 Анализ таймфрейма: {timeframe}")
        
        # Получаем данные для таймфрейма
        tf_candles = data_loader.get_timeframe_data(timeframe)
        print(f"  Свечей на {timeframe}: {len(tf_candles)}")
        
        if len(tf_candles) < 20:
            print(f"  ⚠️ Недостаточно данных для {timeframe}")
            continue
        
        # Находим точки свинга
        swing_points = data_loader.find_swing_points(tf_candles, window=3)
        print(f"  Найдено точек свинга: {len(swing_points)}")
        
        # Разбиваем по типам
        highs = [sp for sp in swing_points if sp['type'] == 'high']
        lows = [sp for sp in swing_points if sp['type'] == 'low']
        print(f"    Пиков (high): {len(highs)}")
        print(f"    Днов (low): {len(lows)}")
        
        # Показываем несколько примеров
        if highs:
            print(f"    Примеры пиков:")
            for i, high in enumerate(highs[:3]):
                print(f"      {i+1}. {high['timestamp']}: {high['price']:.2f}")
        
        if lows:
            print(f"    Примеры днов:")
            for i, low in enumerate(lows[:3]):
                print(f"      {i+1}. {low['timestamp']}: {low['price']:.2f}")
        
        # Обнаруживаем паттерны
        w_patterns = strategy.detect_w_pattern(tf_candles, swing_points)
        print(f"  Найдено паттернов W: {len(w_patterns)}")
        
        # Анализируем каждый паттерн
        for i, pattern in enumerate(w_patterns[:3]):  # Показываем первые 3
            print(f"    Паттерн {i+1}:")
            print(f"      Первый пик: {pattern.first_bottom.timestamp} - {pattern.first_bottom.price:.2f}")
            print(f"      Дно: {pattern.neckline_high.timestamp} - {pattern.neckline_high.price:.2f}")
            print(f"      Второй пик: {pattern.second_bottom.timestamp} - {pattern.second_bottom.price:.2f}")
            print(f"      Высота паттерна: {pattern.pattern_height:.2f}")
            print(f"      Уверенность: {pattern.confidence:.2f}")
            
            # Проверяем валидность
            is_valid = pattern.is_valid(STRATEGY_CONFIG)
            print(f"      Валидность: {'✅' if is_valid else '❌'}")
            
            if is_valid:
                # Генерируем сигнал
                current_price = tf_candles[-1].close
                signal = strategy.generate_trade_signal(pattern, current_price, timeframe)
                
                if signal:
                    print(f"      ✅ Сигнал сгенерирован:")
                    print(f"        Вход: {signal.entry_price:.2f}")
                    print(f"        SL: {signal.stop_loss:.2f}")
                    print(f"        TP: {signal.take_profit:.2f}")
                else:
                    print(f"      ❌ Сигнал не сгенерирован")
                    print(f"        Текущая цена: {current_price:.2f}")
                    print(f"        Цена входа: {pattern.neckline_price:.2f}")

def analyze_price_movements():
    """Анализ движений цены"""
    print("\n📊 Анализ движений цены ETH")
    print("="*40)
    
    data_loader = DataLoader()
    candles = data_loader.load_from_csv("data/ETH_combined_july_2025.csv")
    
    # Конвертируем в DataFrame для анализа
    df = pd.DataFrame([
        {
            'timestamp': c.timestamp,
            'open': c.open,
            'high': c.high,
            'low': c.low,
            'close': c.close,
            'volume': c.volume
        }
        for c in candles
    ])
    
    # Анализируем волатильность
    df['price_change'] = df['close'].pct_change()
    df['volatility'] = df['price_change'].rolling(window=20).std()
    
    print(f"Средняя волатильность: {df['volatility'].mean():.4f}")
    print(f"Максимальная волатильность: {df['volatility'].max():.4f}")
    print(f"Минимальная волатильность: {df['volatility'].min():.4f}")
    
    # Анализируем тренды
    df['sma_20'] = df['close'].rolling(window=20).mean()
    df['trend'] = df['close'] > df['sma_20']
    
    trend_changes = df['trend'].diff().abs().sum()
    print(f"Количество смен тренда: {trend_changes}")
    
    # Показываем периоды с высокой волатильностью
    high_vol_periods = df[df['volatility'] > df['volatility'].quantile(0.8)]
    print(f"Периоды с высокой волатильностью: {len(high_vol_periods)}")
    
    if len(high_vol_periods) > 0:
        print("Примеры периодов с высокой волатильностью:")
        for _, row in high_vol_periods.head(5).iterrows():
            print(f"  {row['timestamp']}: волатильность {row['volatility']:.4f}")

def check_config_parameters():
    """Проверка параметров конфигурации"""
    print("\n⚙️ Проверка параметров конфигурации")
    print("="*40)
    
    config = STRATEGY_CONFIG
    
    print("Параметры паттерна W:")
    print(f"  min_swing_height: {config['w_pattern']['min_swing_height']}")
    print(f"  max_swing_distance: {config['w_pattern']['max_swing_distance']}")
    print(f"  neckline_breakout_threshold: {config['w_pattern']['neckline_breakout_threshold']}")
    
    print("\nПараметры фильтров:")
    print(f"  min_volume: {config['filters']['min_volume']}")
    print(f"  trend_strength: {config['filters']['trend_strength']}")
    print(f"  volatility_threshold: {config['filters']['volatility_threshold']}")
    
    print("\nУровни Фибоначчи:")
    print(f"  entry_level: {config['entry_level']}%")
    print(f"  stop_loss_level: {config['stop_loss_level']}%")
    print(f"  take_profit_level: {config['take_profit_level']}%")

if __name__ == "__main__":
    debug_strategy()
    analyze_price_movements()
    check_config_parameters() 