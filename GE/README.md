# GE Football Analysis

## Stima pre-partita con penaltyblog 1.14.0

Usa `estimate(csv_text, home, away, cutoff)`. Le intestazioni del CSV sono data, casa, ospite, gol_casa, gol_ospite. Usa AAAA-MM-GG. Le gare nella data limite o successive non entrano nella stima. Le prime tre voci di values sono probabilità di vittoria interna, pareggio e vittoria esterna. Le altre due sono gol medi di casa e ospite. Le soglie GE di 20 gare, 3 squadre e 4 presenze per le due squadre sono controlli sul campione. Non attestano l'affidabilità del modello. Esempio sintetico incluso, Blu contro Rossi al 2026-04-01.

Il modulo è incluso nel [progetto centrale](https://github.com/snvvbgp847-maker/GE-Football-Analysis/tree/main/GE) insieme ai test. Si può usare anche separatamente con Python 3.12 importandolo dalla cartella GE.
