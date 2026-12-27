#!/usr/bin/env python3
"""Abstimmung: Zehn feste Fragen stimmen je Aktie dafür oder dagegen. Ergebnis ist der Anteil der Ja-Stimmen in Prozent.

  python3 depot/stimmen.py      rechnet mit aktien.json, kurse.json und news.json und schreibt stimmen.json

Fehlt eine Zahl, enthält sich die Frage. Unter sechs Stimmen gibt es keine Prozentzahl.
Die Zahl sagt nur, wie viele Fragen erfüllt sind. Sie ist keine Gewinnchance und keine Kaufempfehlung.
"""
import datetime as d, json, pathlib, subprocess, sys
from zoneinfo import ZoneInfo
H = pathlib.Path(__file__).parent
lies = lambda n: json.loads((H / n).read_text("utf-8"))
FRAGEN = [("gewinn", "Macht die Firma Gewinn?"), ("umsatz", "Wächst der Umsatz?"), ("gewinnplus", "Wächst der Gewinn?"),
          ("kgv", "Liegt das erwartete KGV unter 25?"), ("dividende", "Gibt es mindestens 1 % Dividende?"),
          ("schwankung", "Liegen Jahrestief und Jahreshoch weniger als 60 % auseinander?"),
          ("trend", "Steht der Kurs in der oberen Hälfte des Jahres?"), ("analysten", "Raten die Analysten im Schnitt zum Kauf?"),
          ("ziel", "Liegt ihr Kursziel mindestens 10 % über dem Kurs?"), ("news", "Gab es in 30 Tagen mehr gute als schlechte News?")]
jetzt = d.datetime.now(ZoneInfo("Europe/Berlin")); heute = jetzt.date().isoformat(); tag = d.date.fromisoformat
kurse = {w["id"]: w["kurse"] for w in lies("kurse.json")["werte"]}
news = [m for m in lies("news.json")["meldungen"] if (jetzt.date() - tag(m["datum"])).days <= 30]
alt = {x["id"]: x for x in lies("stimmen.json")["aktien"]} if (H / "stimmen.json").exists() else {}
def stimmen(a):
    preis, vom, tief, hoch, k = a["preis"], a["preisvom"], a["tief"], a["hoch"], kurse.get(a["id"])
    if k:
        tief, hoch = min([tief] + [x[1] for x in k]), max([hoch] + [x[1] for x in k])
        if k[-1][0] >= vom: vom, preis = k[-1]
    hat = lambda f: isinstance(a.get(f), (int, float))
    n = [m["wirkung"] for m in news if m["aktie"] == a["name"]]; gut, schlecht = n.count("gut"), n.count("schlecht")
    genug = a.get("analysten", 0) >= 5; frisch = abs((tag(vom) - tag(a["stand"])).days) <= 14
    return {"gewinn": a["gewinn"] > 0, "umsatz": a["umsatz_plus"] > 0 if hat("umsatz_plus") else None,
            "gewinnplus": a["gewinn_plus"] > 0 if hat("gewinn_plus") else None, "kgv": a["kgv_erwartet"] < 25 if hat("kgv_erwartet") else None,
            "dividende": a.get("dividende", 0) >= 1, "schwankung": hoch / tief - 1 < .6, "trend": (preis - tief) / (hoch - tief) >= .5,
            "analysten": "kaufen" in a["urteil"] and "ver" not in a["urteil"] if genug and a.get("urteil") else None,
            "ziel": a["ziel"] / preis >= 1.1 if genug and frisch and hat("ziel") else None, "news": gut > schlecht if gut != schlecht else None}
aus = []
for a in lies("aktien.json")["aktien"]:
    s = stimmen(a); ja, alle = sum(v is True for v in s.values()), sum(v is not None for v in s.values())
    p = round(ja / alle * 100) if alle >= 6 else None
    v = [x for x in alt.get(a["id"], {}).get("verlauf", []) if x[0] != heute] + ([[heute, p]] if p is not None else [])
    aus.append({"id": a["id"], "prozent": p, "dafuer": ja, "stimmen_gesamt": alle, "stimmen": {f: None if s[f] is None else int(s[f]) for f, _ in FRAGEN}, "verlauf": v[-90:]})
    davor = v[-2][1] if len(v) > 1 and p is not None else None
    print(f"{a['name']}: " + (f"{p} % dafür ({ja} von {alle})" if p is not None else f"zu wenige Zahlen ({alle} Stimmen)") + (f", davor {davor} %" if davor not in (None, p) else ""))
kopf = {"lauf": jetzt.isoformat(timespec="seconds"), "fragen": [list(f) for f in FRAGEN]}
(H / "stimmen.json").write_text("{\n" + "".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},\n" for k, v in kopf.items())
    + '  "aktien": [\n' + ",\n".join("    " + json.dumps(x, ensure_ascii=False) for x in aus) + "\n  ]\n}\n", "utf-8")
sys.exit(subprocess.run([sys.executable, str(H / "pruefen.py")]).returncode)
