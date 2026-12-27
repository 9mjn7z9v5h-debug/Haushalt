#!/usr/bin/env python3
"""Prüft die Daten von Depot-News vor jedem Commit. Diese Seite ist öffentlich: keine Beträge, keine Anteile, keine Namen."""
import datetime as d, json, pathlib, re, sys
H, F = pathlib.Path(__file__).parent, []
AKTIEN = "Anthropic Pfizer Metaplanet Palantir UiPath StoneCo Bayer Evotec Daikin Markt".split() + ["SFC Energy"]
PRIVAT = re.compile(r"\b(dein|deine[nmrs]?|du|dich|dir|izo|stückzahl|einstand\w*)\b", re.I)
def lade(n):
    try: return json.loads((H / n).read_text("utf-8"))
    except Exception as e: F.append(f"{n}: {e}"); return {}
def zeit(n, x):
    try: assert d.datetime.fromisoformat(x["lauf"]).tzinfo
    except Exception: F.append(f"{n}: lauf fehlt oder hat keine Zeitzone")
def tag(n, t):
    try: assert d.date.fromisoformat(t) <= d.date.today() + d.timedelta(days=1)
    except Exception: F.append(f"{n}: Datum {t!r} ist ungültig")
def text(n, x, felder):
    for f in felder:
        if not isinstance(x.get(f), str) or not x[f].strip(): F.append(f"{n}: Feld {f} fehlt bei {x}")
    for v in x.values():
        if isinstance(v, str) and PRIVAT.search(v): F.append(f"{n}: persönliche Angabe in {v!r}")
    if not str(x.get("url", "")).startswith("https://"): F.append(f"{n}: url muss mit https:// beginnen")
ak = lade("aktien.json"); zeit("aktien.json", ak)
AKTIEN += [x.get("name") for x in ak.get("aktien", [])]
n = lade("news.json"); zeit("news.json", n)
for m in n.get("meldungen", []):
    text("news.json", m, ["datum", "aktie", "titel", "warum", "wirkung", "quelle", "url"]); tag("news.json", m.get("datum"))
    if m.get("aktie") not in AKTIEN: F.append(f"news.json: unbekannte Aktie {m.get('aktie')!r}")
    if m.get("wirkung") not in ("gut", "schlecht", "gemischt", "neutral"): F.append(f"news.json: Wirkung {m.get('wirkung')!r}")
    if set(m) - {"datum", "aktie", "titel", "warum", "wirkung", "quelle", "url"}: F.append(f"news.json: unerlaubtes Feld in {sorted(m)}")
if not 1 <= len(n.get("meldungen", [])) <= 90: F.append("news.json: es sollen 1 bis 90 Meldungen sein, älteste löschen")
a = lade("ausbrueche.json"); zeit("ausbrueche.json", a)
if PRIVAT.search(a.get("satz", "")): F.append("ausbrueche.json: persönliche Angabe in satz")
for t in a.get("treffer", []):
    text("ausbrueche.json", t, ["name", "grund", "vorsicht", "quelle", "url"])
    for f in ("monat", "jahr"):
        if f in t and not isinstance(t[f], (int, float)): F.append(f"ausbrueche.json: {f} muss eine Zahl sein")
k = lade("kurse.json"); zeit("kurse.json", k)
for w in k.get("werte", []):
    r = w.get("kurse", []); tg = [x[0] for x in r]
    if tg != sorted(set(tg)): F.append(f"kurse.json: {w.get('id')} ist nicht nach Datum sortiert oder hat doppelte Tage")
    for x, y in zip(r, r[1:]):
        if not (isinstance(y[1], (int, float)) and y[1] > 0): F.append(f"kurse.json: {w.get('id')} {y}")
        elif abs(y[1] / x[1] - 1) > .45: F.append(f"kurse.json: {w.get('id')} springt am {y[0]} um {y[1] / x[1] - 1:+.0%}, bitte Kurs prüfen")
text("aktien.json", ak.get("penny", {}), ["text", "quelle", "url"])
if len({x.get("id") for x in ak.get("aktien", [])}) != len(ak.get("aktien", [])): F.append("aktien.json: eine id kommt doppelt vor")
for x in ak.get("aktien", []):
    text("aktien.json", x, ["id", "name", "einheit", "quelle", "url"]); wer = f"aktien.json: {x.get('id')}"
    if not re.fullmatch(r"[a-z0-9-]+", str(x.get("id"))): F.append(f"{wer}: id nur aus a-z, 0-9 und -")
    if x.get("einheit") not in ("$", "€", "Yen"): F.append(f"{wer}: Einheit {x.get('einheit')!r}")
    for f in ("preisvom", "stand"): tag(wer, x.get(f))
    if not all(isinstance(x.get(f), (int, float)) for f in ("preis", "tief", "hoch", "gewinn")): F.append(f"{wer}: preis, tief, hoch und gewinn müssen Zahlen sein")
    elif not 0 < x["tief"] * .97 <= x["preis"] <= x["hoch"] * 1.03: F.append(f"{wer}: Preis liegt nicht zwischen Tief und Hoch")
    for f in ("kgv", "kgv_erwartet", "dividende", "analysten", "ziel", "umsatz_plus", "gewinn_plus"):
        if f in x and not isinstance(x[f], (int, float)): F.append(f"{wer}: {f} muss eine Zahl sein")
    if x.get("urteil", "halten") not in ("stark kaufen", "kaufen", "halten", "verkaufen", "stark verkaufen"): F.append(f"{wer}: Urteil {x['urteil']!r}")
    for f in ("dafuer", "dagegen"):
        l = x.get(f)
        if not (isinstance(l, list) and 1 <= len(l) <= 3 and all(isinstance(t, str) and 0 < len(t) <= 130 for t in l)): F.append(f"{wer}: {f} braucht 1 bis 3 kurze Sätze")
        elif any(PRIVAT.search(t) for t in l): F.append(f"{wer}: persönliche Angabe in {f}")
st = lade("stimmen.json"); zeit("stimmen.json", st)
for x in st.get("aktien", []):
    v = [y for y in x["stimmen"].values() if y is not None]
    if x["id"] not in {y.get("id") for y in ak.get("aktien", [])}: F.append(f"stimmen.json: {x['id']} fehlt in aktien.json, bitte stimmen.py neu ausführen")
    if len(x["stimmen"]) != len(st["fragen"]) or x["prozent"] != (round(sum(v) / len(v) * 100) if len(v) >= 6 else None): F.append(f"stimmen.json: {x['id']} ist falsch gezählt")
s = lade("simulation.json"); zeit("simulation.json", s)
if "gewichte" in json.dumps(s): F.append("simulation.json: Gewichte gehören nicht in die öffentliche Seite")
for w in s.get("werte", []):
    if len(w["faecher"]["50"]) != 53 or abs(sum(w["verteilung"]) - 100) > 1: F.append(f"simulation.json: {w['id']} ist unvollständig")
print("\n".join(F) if F else "Alles in Ordnung."); sys.exit(bool(F))
