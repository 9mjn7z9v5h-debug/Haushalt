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
