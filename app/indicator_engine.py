import pandas as pd
import ta # Using 'ta' library as 'pandas_ta' is not compatible with Python 3.11 in the sandbox

class IndicatorEngine:
    """
    A unified engine for calculating technical indicators.
    """
    def __init__(self):
        pass

    def calculate_indicators(self, df: pd.DataFrame, indicators_config: dict) -> pd.DataFrame:
        """
        Calculates a list of technical indicators on the provided DataFrame.

        :param df: DataFrame with OHLCV data (must have 'Open', 'High', 'Low', 'Close', 'Volume' columns).
        :param indicators_config: Dictionary of indicators to calculate, e.g.,
                                  {'RSI': {'window': 14}, 'MACD': {'window_fast': 12, 'window_slow': 26}}
        :return: DataFrame with new columns for the calculated indicators.
        """
        if df.empty:
            return df

        # Ensure the DataFrame has the required columns
        required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        for col in required_cols:
            if col not in df.columns:
                raise ValueError(f"DataFrame is missing required column: {col}")

        for indicator_name, params in indicators_config.items():
            indicator_name = indicator_name.upper()
            
            try:
                if indicator_name == 'RSI':
                    df[f'RSI_{params.get("window", 14)}'] = ta.momentum.RSIIndicator(
                        close=df['Close'], window=params.get('window', 14), fillna=False
                    ).rsi()
                
                elif indicator_name == 'MACD':
                    macd_indicator = ta.trend.MACD(
                        close=df['Close'],
                        window_fast=params.get('window_fast', 12),
                        window_slow=params.get('window_slow', 26),
                        window_sign=params.get('window_sign', 9),
                        fillna=False
                    )
                    df['MACD_line'] = macd_indicator.macd()
                    df['MACD_signal'] = macd_indicator.macd_signal()
                    df['MACD_diff'] = macd_indicator.macd_diff()

                elif indicator_name == 'SMA':
                    df[f'SMA_{params.get("window", 20)}'] = ta.trend.SMAIndicator(
                        close=df['Close'], window=params.get('window', 20), fillna=False
                    ).sma_indicator()
                
                # Add more indicators as needed (e.g., Bollinger Bands, ADX, etc.)
                
            except Exception as e:
                print(f"Error calculating indicator {indicator_name}: {e}")
                continue

        return df

    def get_indicator_value(self, df: pd.DataFrame, indicator_key: str):
        """
        Retrieves the latest value of a calculated indicator from the DataFrame.
        """
        if indicator_key in df.columns and not df.empty:
            return df[indicator_key].iloc[-1]
        return None
