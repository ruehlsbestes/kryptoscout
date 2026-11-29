"""Runde 3: zehn vorab festgelegte Strategien, alle mit Bitcoin-Filter."""
import talib.abstract as ta

from muster import Basis
from muster_filter import mit_filter


class Regel(Basis):
    """Unterklassen liefern (kaufen, verkaufen) als Bedingungen."""
    def populate_indicators(self, df, metadata):
        return df

    def populate_entry_trend(self, df, metadata):
        df.loc[self.regeln(df)[0] & (df.volume > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df, metadata):
        df.loc[self.regeln(df)[1], "exit_long"] = 1
        return df


class Tag(Regel):
    timeframe = "1d"
    stoploss = -0.20


def e(df, n):
    return ta.EMA(df, timeperiod=n)


def kreuzt(a, b):
    return (a > b) & (a.shift(1) <= b.shift(1))


class _Macd(Regel):
    def regeln(self, df):
        m = ta.MACD(df)
        return kreuzt(m.macd, m.macdsignal) & (df.close > e(df, 200)), m.macd < m.macdsignal


class _BollAusbruch(Regel):
    def regeln(self, df):
        b = ta.BBANDS(df, timeperiod=20, nbdevup=2.0, nbdevdn=2.0)
        return (df.close > b.upperband) & (df.close > e(df, 200)), df.close < b.middleband


class _BollRueck(Regel):
    def regeln(self, df):
        b = ta.BBANDS(df, timeperiod=20, nbdevup=2.0, nbdevdn=2.0)
        return (df.close < b.lowerband) & (df.close > e(df, 200)), df.close > b.middleband


class _Momentum(Tag):
    def regeln(self, df):
        r = df.close / df.close.shift(30) - 1
        return r > 0.10, r < 0


class _Donchian(Tag):
    def regeln(self, df):
        return (df.close > df.high.rolling(20).max().shift(1),
                df.close < df.low.rolling(10).min().shift(1))


class _Goldkreuz(Tag):
    def regeln(self, df):
        a, b = e(df, 50), e(df, 200)
        return a > b, a < b


class _Keltner(Regel):
    def regeln(self, df):
        mitte, atr = e(df, 20), ta.ATR(df, timeperiod=14)
        return (df.close > mitte + 2 * atr) & (df.close > e(df, 200)), df.close < mitte


class _Adx(Regel):
    def regeln(self, df):
        adx = ta.ADX(df, timeperiod=14)
        p, m = ta.PLUS_DI(df, timeperiod=14), ta.MINUS_DI(df, timeperiod=14)
        return (adx > 25) & (p > m) & (df.close > e(df, 200)), p < m


class _RsiStark(Tag):
    def regeln(self, df):
        r = ta.RSI(df, timeperiod=14)
        return r > 60, r < 45


class _Volumen(Regel):
    def regeln(self, df):
        hoch = df.high.rolling(20).max().shift(1)
        viel = df.volume > 2 * df.volume.rolling(50).mean().shift(1)
        return (df.close > hoch) & viel, df.close < df.low.rolling(10).min().shift(1)


class Macd(mit_filter(_Macd)): pass
class BollAusbruch(mit_filter(_BollAusbruch)): pass
class BollRueck(mit_filter(_BollRueck)): pass
class Momentum(mit_filter(_Momentum)): pass
class Donchian(mit_filter(_Donchian)): pass
class Goldkreuz(mit_filter(_Goldkreuz)): pass
class Keltner(mit_filter(_Keltner)): pass
class Adx(mit_filter(_Adx)): pass
class RsiStark(mit_filter(_RsiStark)): pass
class Volumen(mit_filter(_Volumen)): pass
