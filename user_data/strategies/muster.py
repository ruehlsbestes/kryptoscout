"""Vier einfache Strategien mit fest gewählten Werten (nichts nachträglich optimiert)."""
import talib.abstract as ta
from freqtrade.strategy import IStrategy


class Basis(IStrategy):
    INTERFACE_VERSION = 3
    timeframe = "4h"
    startup_candle_count = 220
    minimal_roi = {"0": 100}          # kein festes Gewinnziel: die Regel entscheidet
    stoploss = -0.10                  # Notbremse
    process_only_new_candles = True
    use_exit_signal = True


class Trend(Basis):
    """Kaufen, wenn der schnelle Durchschnitt den langsamen nach oben kreuzt."""
    def populate_indicators(self, df, metadata):
        df["e20"], df["e50"], df["e200"] = (ta.EMA(df, timeperiod=n) for n in (20, 50, 200))
        return df

    def populate_entry_trend(self, df, metadata):
        kreuz = (df.e20 > df.e50) & (df.e20.shift(1) <= df.e50.shift(1))
        df.loc[kreuz & (df.close > df.e200) & (df.volume > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df, metadata):
        df.loc[df.e20 < df.e50, "exit_long"] = 1
        return df


class Ausbruch(Basis):
    """Kaufen bei neuem 55-Kerzen-Hoch, verkaufen bei neuem 20-Kerzen-Tief."""
    def populate_indicators(self, df, metadata):
        df["hoch"] = df.high.rolling(55).max().shift(1)
        df["tief"] = df.low.rolling(20).min().shift(1)
        df["e200"] = ta.EMA(df, timeperiod=200)
        return df

    def populate_entry_trend(self, df, metadata):
        df.loc[(df.close > df.hoch) & (df.close > df.e200) & (df.volume > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df, metadata):
        df.loc[df.close < df.tief, "exit_long"] = 1
        return df


class Ruecksetzer(Basis):
    """Im Aufwärtstrend nach kurzem Absacker kaufen, bei Erholung verkaufen."""
    stoploss = -0.08

    def populate_indicators(self, df, metadata):
        df["rsi"] = ta.RSI(df, timeperiod=3)
        df["s5"] = ta.SMA(df, timeperiod=5)
        df["s200"] = ta.SMA(df, timeperiod=200)
        return df

    def populate_entry_trend(self, df, metadata):
        df.loc[(df.close > df.s200) & (df.rsi < 15) & (df.volume > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df, metadata):
        df.loc[df.close > df.s5, "exit_long"] = 1
        return df


class Langfrist(Basis):
    """Nur halten, solange der Kurs über dem 100-Tage-Durchschnitt liegt."""
    timeframe = "1d"
    startup_candle_count = 110
    stoploss = -0.25

    def populate_indicators(self, df, metadata):
        df["s100"] = ta.SMA(df, timeperiod=100)
        return df

    def populate_entry_trend(self, df, metadata):
        df.loc[(df.close > df.s100 * 1.03) & (df.volume > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df, metadata):
        df.loc[df.close < df.s100 * 0.97, "exit_long"] = 1
        return df
