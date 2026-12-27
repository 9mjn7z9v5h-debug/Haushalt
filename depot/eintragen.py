#!/usr/bin/env python3
"""Trägt neue Daten in Depot-News ein, setzt die Uhrzeit des Laufs und prüft danach alles.

  python3 depot/eintragen.py news < neu.json              Liste neuer Meldungen, [] wenn es nichts Neues gibt
  python3 depot/eintragen.py ausbrueche "Satz" < neu.json  Liste aller aktuellen Treffer, ersetzt die alten
  python3 depot/eintragen.py ausbrueche                    nur die Uhrzeit setzen, Treffer bleiben
  python3 depot/eintragen.py kurse anthropic < neu.csv     Zeilen JJJJ-MM-TT,Kurs in beliebiger Reihenfolge
  python3 depot/eintragen.py aktien < neu.json             Liste geänderter Aktien, nur id und die neuen Felder; null löscht ein Feld

Felder einer Aktie in aktien.json: id, name, preis, einheit ($, € oder Yen), preisvom, tief und hoch (52 Wochen), stand (Datum der
Kennzahlen), gewinn (Mrd., letzte 12 Monate, Verlust mit Minus), umsatz_plus und gewinn_plus (Veränderung zum Vorjahr in Prozent), kgv, kgv_erwartet, dividende (Prozent), analysten (Anzahl), urteil (stark kaufen, kaufen,
halten, verkaufen: Meinung der Analysten), ziel (mittleres Kursziel), termin, dafuer und dagegen (je 1 bis 3 kurze Fakten), quelle, url.
Die Einteilung nach Risiko rechnet die Seite selbst aus, die Abstimmung in Prozent macht stimmen.py.
"""
import datetime as d, json, pathlib, re, subprocess, sys
from zoneinfo import ZoneInfo
H = pathlib.Path(__file__).parent
FELDER = ["datum", "aktie", "titel", "warum", "wirkung", "quelle", "url"]
jetzt = lambda: d.datetime.now(ZoneInfo("Europe/Berlin")).isoformat(timespec="seconds")
lies = lambda n: json.loads((H / n).read_text("utf-8"))
def liste(x): return "[\n" + ",\n".join("    " + json.dumps(z, ensure_ascii=False) for z in x) + "\n  ]"
def schreib(n, kopf, feld, x):
    k = "".join(f'  {json.dumps(a)}: {json.dumps(b, ensure_ascii=False)},\n' for a, b in kopf.items())
    (H / n).write_text("{\n" + k + f'  "{feld}": ' + liste(x) + "\n}\n", "utf-8")
norm = lambda s: re.sub(r"\W+", "", s.lower())
art, arg = sys.argv[1], sys.argv[2:]
if art == "news":
    alt = lies("news.json")["meldungen"]; da = {(m["aktie"], norm(m["titel"])) for m in alt}
    neu = [{f: m[f] for f in FELDER} for m in json.load(sys.stdin)]
    neu = [m for m in neu if (m["aktie"], norm(m["titel"])) not in da]
    alle = sorted(neu + alt, key=lambda m: m["datum"], reverse=True)[:80]
    schreib("news.json", {"lauf": jetzt()}, "meldungen", alle); print(f"{len(neu)} neu, {len(alle)} insgesamt")
elif art == "ausbrueche":
    a = lies("ausbrueche.json")
    if arg: a = {"satz": arg[0], "treffer": json.load(sys.stdin)}
    schreib("ausbrueche.json", {"lauf": jetzt(), "satz": a["satz"]}, "treffer", a["treffer"]); print(len(a["treffer"]), "Treffer")
elif art == "kurse":
    k = lies("kurse.json"); w = next(x for x in k["werte"] if x["id"] == arg[0]); da = dict(w["kurse"]); letzter = max(da); n = 0
    for t, v in re.findall(r"(\d{4}-\d\d-\d\d)\s*[,;]\s*([\d.]+)", sys.stdin.read()):
        if t not in da: n += 1
        if t not in da and t >= min(da) or t == letzter: da[t] = float(v)
    w["kurse"] = [list(x) for x in sorted(da.items())]
    schreib("kurse.json", {"lauf": jetzt()}, "werte", k["werte"]); print(f'{w["name"]}: {n} neue Tage, letzter Kurs {w["kurse"][-1]}')
elif art == "aktien":
    k = lies("aktien.json"); alle = {x["id"]: x for x in k["aktien"]}; neu = json.load(sys.stdin)
    for x in neu:
        y = {**alle.get(x["id"], {}), **x}; alle[x["id"]] = {f: v for f, v in y.items() if v is not None}
    schreib("aktien.json", {"lauf": jetzt(), "penny": k["penny"]}, "aktien", list(alle.values())); print(f"{len(neu)} eingetragen, {len(alle)} insgesamt")
else: sys.exit(__doc__)
sys.exit(subprocess.run([sys.executable, str(H / "pruefen.py")]).returncode)
