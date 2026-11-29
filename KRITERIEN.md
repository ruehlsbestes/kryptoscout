# Vor dem ersten Test festgelegt (29.11.2026), danach nicht mehr ändern
Strategien: Trend, Ausbruch, Ruecksetzer, Langfrist (4h bzw. 1d), 10 EUR-Paare, Binance-Daten.
Kosten: 0,15 % je Order (Gebühr + Kursaufschlag).
Alt: 2021-01-01 bis 2024-12-31. Neu (Kontrolle): ab 2025-01-01.
Bestanden nur, wenn:
- in beiden Zeiträumen im Plus
- im neuen Zeitraum mindestens 50 Trades
- größter Zwischenverlust unter 30 % in beiden Zeiträumen
- im neuen Zeitraum besser als einfach halten

## Zweite Runde (vor dem Test festgelegt, nur diese eine Variante)
Marktfilter: Kauf nur, wenn BTC/EUR (Tageskerze) über seinem 100-Tage-Durchschnitt schließt;
liegt er darunter, wird alles verkauft. Gleiche Kriterien wie oben.
Hinweis: Der Zeitraum ab 2025 ist schon bekannt, ein Bestehen wäre nur ein Hinweis.

## Cloud-Beobachtung ab 29.11.2026 12:00 UTC
AusbruchF, Regeln unverändert. Datenquelle Bitvavo (config.cloud.json), weil Binance die
GitHub-Server sperrt. Hat die Rücktests NICHT bestanden (Zwischenverlust 34,7 % statt < 30 %).

## Dritte Runde (29.11., Liste vor dem Test festgelegt, höchstens diese 10, keine Nachbesserung)
Alle mit Bitcoin-Filter, gleiche Kriterien, Binance-Daten: Macd, BollAusbruch, BollRueck, Momentum,
Donchian, Goldkreuz, Keltner, Adx, RsiStark, Volumen (Regeln in user_data/strategies/runde3.py).

Ergebnis Runde 3: Volumen und BollRueck bestehen formal. Nachprüfung zeigt: wackelig
(BollRueck im Minus bei doppelten Kosten und mit Bitvavo-Daten; beide ab 2025 im Minus ohne
die 5 besten Trades). Beide ab 29.11.2026 12:00 UTC zusätzlich in der Beobachtung.
