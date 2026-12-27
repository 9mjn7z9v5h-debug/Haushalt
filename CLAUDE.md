# Haushalts-App (Izo & Selina)

Web-App (index.html), Daten in Firebase Firestore, online über GitHub Pages aus diesem Repo (Branch main).

## Rezept in die App schicken

Wenn Izo ein Rezept „in die App“ haben will:

1. In `rezepte.json` einen neuen Eintrag ans Ende von `rezepte` anhängen:
   - `id`: eindeutig und nie wiederverwendet, z. B. `2026-12-03-linsensuppe` (nur A–Z, a–z, 0–9, `-`, `_`)
   - `t`: Name des Rezepts
   - `ing`: Zutaten, eine pro Zeile (`\n`), Menge vorne, z. B. `150 g Mehl`, `2 Eier`. Dann funktioniert „Zutaten → Einkaufsliste“.
   - `note`: Portionen/Zeit, nummerierte Schritte, Tipps (Zeilen mit `\n`)
   - optional `"idea": true` = „Idee für nächste Woche“
2. Committen und auf `main` pushen. GitHub Pages braucht ca. 1–2 Min.
3. Beim nächsten Öffnen der App wird das Rezept einmalig unter Essensplan → Rezepte übernommen (Hinweis „Neues Rezept im Essensplan“).

Bereits übernommene IDs stehen in Firestore unter `config/imp`. Ein in der App gelöschtes Rezept kommt deshalb nicht zurück. Alte Einträge in `rezepte.json` können stehen bleiben. Ein nachträglich geänderter Eintrag wird nicht noch einmal übernommen, für eine Korrektur also eine neue `id` vergeben.

## Depot-News (Ordner `depot/`)

Eigene, von der Haushalts-App getrennte Seite: https://9mjn7z9v5h-debug.github.io/Haushalt/depot/ . Geplante Aufgaben von Claude aktualisieren sie, jede nur ihre eigenen Dateien:

- **News Agent:** `news.json` und `kurse.json`
- **Chart Screener:** `ausbrueche.json`
- **Time Maschine:** `kurse.json` und `simulation.json` (über `python3 depot/simulation.py '<Gewichte>'`)

Dazu kommt `aktien.json` mit Kennzahlen, Dafür und Dagegen je Aktie (über `python3 depot/eintragen.py aktien`, Aufgabe **Aktien-Check**) und `stimmen.json` mit der Abstimmung in Prozent (nur über `python3 depot/stimmen.py`, Aufgabe **Abstimmung**). Dort stehen nur Fakten und Meinungen von Analysten, keine eigene Kauf- oder Verkaufsempfehlung.

Regeln:

1. **Das Repo ist öffentlich.** Nie Beträge, Anteile, Stückzahlen, Kaufkurse oder Namen eintragen, auch nicht in Commit-Texten. Die Gewichte für die Simulation stehen nur in der geplanten Aufgabe.
2. Daten nur über `python3 depot/eintragen.py` eintragen (Anleitung steht oben in der Datei), nicht von Hand. Vor jedem Commit `python3 depot/pruefen.py` ausführen, nur committen, wenn „Alles in Ordnung.“ erscheint.
3. `index.html` enthält nur die Darstellung und wird von den Aufgaben nicht geändert. Dateien außerhalb von `depot/` gehören zur Haushalts-App und bleiben unberührt.
4. Auf `main` pushen. Bei einem Konflikt `git pull --rebase` und noch einmal pushen, nie mit `--force`.
