#!/usr/bin/env python3
"""Time Maschine: spielt 10.000 mögliche Jahre durch und schreibt simulation.json.

Aufruf: python3 simulation.py '{"anthropic": 1, "pfizer": 1, ...}'
Die Gewichte kommen nur über den Aufruf. Sie werden weder gespeichert noch in simulation.json geschrieben.
Kurse kommen aus kurse.json. Annahme: Kurse steigen und fallen im Schnitt nicht (Trend herausgerechnet).
"""
import datetime as d, json, pathlib, sys
import numpy as np

HIER = pathlib.Path(__file__).parent
N, WOCHEN = 10000, 52
NAMEN = {"anthropic": "Anthropic", "metaplanet": "Metaplanet", "pfizer": "Pfizer", "tech": "S&P 500 IT", "welt": "Welt-ETFs"}
STUFEN = [-1, -.6, -.4, -.2, 0, .2, .4, .6, 1, 1e9]

def wochen(k):
    """Letzter Kurs je Kalenderwoche (Do oder Fr), daraus Wochenrenditen aufeinanderfolgender Wochen."""
    w = {t.isocalendar()[:2]: v for t, v in k if t.weekday() >= 3}
    s, r = sorted(w), {}
    for a, b in zip(s, s[1:]):
        if (d.date.fromisocalendar(*b, 5) - d.date.fromisocalendar(*a, 5)).days == 7:
            r[b] = w[b] / w[a] - 1
    return r

def tage(k):
    """Tagesrenditen, Lücken über 5 Tage bleiben draußen."""
    return np.array([b[1] / a[1] - 1 for a, b in zip(k, k[1:]) if (b[0] - a[0]).days <= 5])

def main(gewichte, seed=1):
    g = np.random.default_rng(seed)
    roh = {w["id"]: sorted((d.date.fromisoformat(t), float(v)) for t, v in w["kurse"]) for w in json.loads((HIER / "kurse.json").read_text("utf-8"))["werte"]}
    fehlt = [k for k in gewichte if k not in roh or k not in NAMEN]
    if fehlt: sys.exit(f"Unbekannte Werte: {fehlt}")
    R = {k: wochen(roh[k]) for k in gewichte}
    lang = [k for k in gewichte if len(R[k]) >= 30]
    kurz = [k for k in gewichte if k not in lang]
    gem = sorted(set.intersection(*(set(R[k]) for k in lang)))
    i, P = g.integers(0, len(gem), (N, WOCHEN)), {}
    for k in lang:                      # gleiche Wochen für alle, damit gemeinsame Bewegungen erhalten bleiben
        x = np.array([R[k][j] for j in gem]); P[k] = np.cumprod(1 + (x - x.mean())[i], axis=1)
    for k in kurz:                      # kurze Historie: aus Tagen, unabhängig vom Markt
        x = tage(roh[k]); P[k] = np.cumprod((1 + (x - x.mean())[g.integers(0, len(x), (N, WOCHEN, 5))]).prod(axis=2), axis=1)
    mix = lambda ks: sum(gewichte[k] * P[k] for k in ks) / sum(gewichte[k] for k in ks)
    alle = [("depot", "Gesamtes Depot", mix(gewichte))]
    if "anthropic" in gewichte and len(gewichte) > 1:
        alle.append(("ohne", "Ohne Anthropic", mix([k for k in gewichte if k != "anthropic"])))
    alle += [(k, NAMEN[k], P[k]) for k in NAMEN if k in gewichte]
    aus = []
    for id_, name, p in alle:
        p = np.hstack([np.ones((N, 1)), p]); e = p[:, -1] - 1
        z = lambda v: [int(round(float(x))) for x in v]
        aus.append(dict(id=id_, name=name,
            faecher={str(q): z((np.percentile(p, q, axis=0) - 1) * 100) for q in (5, 25, 50, 75, 95)},
            pfade=[z((r[::2] - 1) * 100) for r in p[:24]],
            verteilung=[round(float(((e >= a) & (e < b)).mean() * 100), 1) for a, b in zip(STUFEN, STUFEN[1:])],
            verlust20=int(round(float((e < -.2).mean() * 100))), gewinn20=int(round(float((e > .2).mean() * 100)))))
    stand = {k: roh[k][-1][0].isoformat() for k in gewichte}
    jetzt = d.datetime.now(d.timezone.utc).astimezone(__import__("zoneinfo").ZoneInfo("Europe/Berlin"))
    (HIER / "simulation.json").write_text(json.dumps(dict(lauf=jetzt.isoformat(timespec="seconds"), durchlaeufe=N, wochen=len(gem), stand=stand, werte=aus), ensure_ascii=False, separators=(",", ":")), "utf-8")
    print("gemeinsame Wochen:", len(gem), "| kurze Historie:", {k: len(tage(roh[k])) for k in kurz})
    for w in aus: print(f'{w["name"]:16} 1 Jahr: {w["faecher"]["5"][-1]:+d} / {w["faecher"]["50"][-1]:+d} / {w["faecher"]["95"][-1]:+d} %  über 20 % Verlust: {w["verlust20"]} %')

if __name__ == "__main__":
    main(json.loads(sys.argv[1]), *(int(x) for x in sys.argv[2:]))
