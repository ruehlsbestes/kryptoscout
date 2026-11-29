"""Die vier Strategien mit Marktfilter: nur investiert, wenn Bitcoin im Aufwärtstrend ist."""
import talib.abstract as ta
from freqtrade.strategy import informative

import muster


def mit_filter(basis):
    class Gefiltert(basis):
        @informative("1d", "BTC/{stake}")
        def populate_indicators_btc(self, df, metadata):
            df["auf"] = (df["close"] > ta.SMA(df, timeperiod=100)).astype(int)
            return df

        def populate_entry_trend(self, df, metadata):
            df = super().populate_entry_trend(df, metadata)
            df.loc[df["btc_eur_auf_1d"] != 1, "enter_long"] = 0
            return df

        def populate_exit_trend(self, df, metadata):
            df = super().populate_exit_trend(df, metadata)
            df.loc[df["btc_eur_auf_1d"] == 0, "exit_long"] = 1
            return df

    return Gefiltert


class TrendF(mit_filter(muster.Trend)):
    pass


class AusbruchF(mit_filter(muster.Ausbruch)):
    pass


class RuecksetzerF(mit_filter(muster.Ruecksetzer)):
    pass


class LangfristF(mit_filter(muster.Langfrist)):
    pass
