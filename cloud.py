"""Spielgeld-Beobachtung: rechnet nach, was die Strategien seit dem Starttag gehandelt hätte.

Die Regeln liegen fest (user_data/strategies). Gerechnet wird jedes Mal neu ab START,
nur mit Kursen, die es beim Festlegen noch nicht gab. Es wird nie echt gehandelt.
"""
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from freqtrade.data.btanalysis import load_backtest_data
from freqtrade.data.history import load_pair_history
from freqtrade.enums import CandleType

HIER = Path(__file__).resolve().parent
DATEN = HIER / "user_data"
SEITE = HIER / "site"
START = int(os.environ.get("START", datetime(2026, 11, 29, 12, tzinfo=timezone.utc).timestamp()))
KAPITAL = 5000.0
GEBUEHR = 0.0015
# Jede Strategie hat ihr eigenes Spielgeld-Konto.
STRATEGIEN = {"AusbruchF": "Ausbruch", "Volumen": "Volumen-Ausbruch", "BollRueck": "Bollinger-Rücksetzer"}


def freqtrade(*befehl):
    subprocess.run([sys.executable, "-m", "freqtrade", *befehl, "-c", str(HIER / "config.cloud.json"),
                    "--userdir", str(DATEN)], check=True)


def rechnen():
    freqtrade("download-data", "-t", "4h", "1d", "--timerange", "20260101-")
    paare = json.loads((HIER / "config.cloud.json").read_text())["exchange"]["pair_whitelist"]
    kurse = {}
    for paar in paare:
        df = load_pair_history(paar, "4h", DATEN / "data" / "bitvavo", candle_type=CandleType.SPOT)
        # Ohne frische Kurse lieber abbrechen als falsche Ergebnisse zeigen.
        if df.empty or (datetime.now(timezone.utc) - df.date.iloc[-1]).total_seconds() > 24 * 3600:
            sys.exit(f"Keine frischen Kurse für {paar}")
        kurse[paar] = (float(df.close.iloc[-1]), df.date.iloc[-1])
    letzte = max(d for _, d in kurse.values())
    if letzte.timestamp() < START + 8 * 3600:
        return [], letzte  # seit dem Start gibt es noch zu wenige Kerzen
    trades = [t for name in STRATEGIEN for t in nachrechnen(name, kurse)]
    return trades, letzte


def nachrechnen(name, kurse):
    ordner = DATEN / "backtest_results"
    shutil.rmtree(ordner, ignore_errors=True)
    ordner.mkdir(parents=True)
    freqtrade("backtesting", "--strategy", name, "--timerange", f"{START}-",
              "--fee", str(GEBUEHR), "--cache", "none", "--export", "trades")
    trades = []
    for t in load_backtest_data(ordner).to_dict("records"):
        offen = t["exit_reason"] == "force_exit"
        kurs = kurse[t["pair"]][0] if offen else float(t["close_rate"])
        prozent = kurs * (1 - GEBUEHR) / (float(t["open_rate"]) * (1 + GEBUEHR)) - 1
        einsatz = float(t["stake_amount"])
        trades.append({"strategie": name, "paar": t["pair"], "offen": offen, "kauf_zeit": t["open_date"].isoformat(),
                       "kauf": float(t["open_rate"]), "kurs": kurs, "einsatz": einsatz,
                       "verkauf_zeit": None if offen else t["close_date"].isoformat(),
                       "prozent": prozent,
                       "euro": einsatz * (1 + GEBUEHR) * prozent})
    return trades


def melden(titel, text):
    kanal = os.environ.get("NTFY_TOPIC")
    if not kanal:
        return
    daten = json.dumps({"topic": kanal, "title": titel, "message": text}).encode()
    urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/", data=daten), timeout=20).read()


def neuigkeiten(alt, neu):
    schluessel = lambda t: (t.get("strategie", "AusbruchF"), t["paar"], t["kauf_zeit"])
    vorher = {schluessel(t): t["offen"] for t in alt}
    for t in neu:
        k = schluessel(t)
        wer = STRATEGIEN[t["strategie"]]
        if k not in vorher and t["offen"]:
            yield f"Krypto-Spielgeld: Kauf {t['paar']}", f"{wer}: Kurs {t['kauf']:g} €, Einsatz {t['einsatz']:.0f} €"
        elif not t["offen"] and vorher.get(k, True):
            yield (f"Krypto-Spielgeld: Verkauf {t['paar']}",
                   f"{wer}: Ergebnis {t['prozent']:+.2%} ({t['euro']:+.2f} €)")


def main():
    alt_datei = HIER / "alt.json"
    alt = json.loads(alt_datei.read_text())["trades"] if alt_datei.exists() else None
    trades, letzte = rechnen()
    konten = {n: {"name": titel, "wert": KAPITAL + sum(t["euro"] for t in trades if t["strategie"] == n)}
              for n, titel in STRATEGIEN.items()}
    stand = {"zeit": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "start": datetime.fromtimestamp(START, timezone.utc).isoformat(),
             "kurse_bis": letzte.isoformat(), "kapital": KAPITAL, "konten": konten,
             "trades": trades}
    SEITE.mkdir(exist_ok=True)
    (SEITE / "stand.json").write_text(json.dumps(stand, indent=1))
    shutil.copy(HIER / "seite.html", SEITE / "index.html")
    if alt is None:
        melden("Krypto-Spielgeld läuft", "Beobachtung gestartet. Du bekommst Meldungen bei Kauf und Verkauf.")
    for titel, text in neuigkeiten(alt or [], trades):
        melden(titel, text)
    print(f"Fertig: {len(trades)} Trades, " + ", ".join(f"{n} {k['wert']:.2f} €" for n, k in konten.items()))


if __name__ == "__main__":
    main()
