"""Benchmark di settore: ISTAT (per classe di addetti) + Eurostat (totale, controllo incrociato).

Uso:  python benchmark.py 56.10            un codice ATECO 2007, da 2 a 4 cifre (oltre viene troncato)
      python benchmark.py 56.10 45.20 96.02   piu' codici = UNA sola query ISTAT
      python benchmark.py --test          controllo delle formule, senza rete
ISTAT blocca l'IP per 1-2 giorni oltre 5 query al minuto: passare piu' codici insieme, mai in ciclo.
"""
import csv, io, json, re, sys, urllib.error, urllib.parse, urllib.request

ISTAT = "https://esploradati.istat.it/SDMXWS/rest/data/161_267_DF_DCSP_SBSNAZ_3/A.IT.{v}.{c}...?startPeriod={a}"
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sbs_ovw_act?"
VOCI = {"11110": "imprese", "12110": "fatt", "12100": "materie", "12200": "servizi", "12300": "affitti",
        "13310": "pers", "12170": "mol", "16110": "addetti", "16130": "dip"}
ES = {"ENT_NR": "imprese", "NETTUR_MEUR": "fatt", "EXPN_SAL_BEN_MEUR": "pers", "GOS_MEUR": "mol",
      "EMP_NR": "addetti", "SAL_NR": "dip"}
CLASSI = {"W0_1": "0-1", "W2_9": "2-9", "W10_19": "10-19", "W20_49": "20-49", "W50_249": "50-249", "TOTAL": "totale"}
SEZIONI = [(5, 9, "B"), (10, 33, "C"), (35, 35, "D"), (36, 39, "E"), (41, 43, "F"), (45, 47, "G"), (49, 53, "H"),
           (55, 56, "I"), (58, 63, "J"), (68, 68, "L"), (69, 75, "M"), (77, 82, "N"), (85, 85, "P"),
           (86, 88, "Q"), (90, 93, "R"), (95, 96, "S")]
DAL = 2022


def scarica(url, accept):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "python-urllib"})
    return urllib.request.urlopen(req, timeout=90).read().decode("utf-8")


def indicatori(d):
    """Percentuali sul fatturato; fatt, pers e mol in migliaia di euro. None se il dato manca o e' riservato."""
    f = d.get("fatt")
    def pc(x): return None if x is None or not f else 100 * x / f
    r = {k: pc(d.get(k)) for k in ("mol", "pers", "materie", "servizi", "affitti")}
    r["fatt_add"] = f / d["addetti"] if f and d.get("addetti") else None
    r["costo_dip"] = d["pers"] / d["dip"] if d.get("pers") and d.get("dip") else None
    # MOL rettificato: a ogni indipendente si imputa il costo medio di un dipendente della stessa classe
    ok = r["costo_dip"] is not None and d.get("mol") is not None and d.get("addetti")
    r["mol_rett"] = pc(d["mol"] - r["costo_dip"] * (d["addetti"] - d["dip"])) if ok else None
    return r


def riga(anno, classe, d):
    r = indicatori(d)
    n = lambda k: "n/d" if r[k] is None else f"{r[k]:.1f}"
    return "  ".join([anno, f"{classe:<8}"] + [f"{n(k):>8}" for k in
        ("mol", "mol_rett", "pers", "materie", "servizi", "affitti", "fatt_add", "costo_dip")] + [f"{d.get('imprese') or 0:>9.0f}"])


def istat(codici):
    testo = scarica(ISTAT.format(v="+".join(VOCI), c="+".join(codici), a=DAL), "application/vnd.sdmx.data+csv;version=1.0.0")
    out = {}
    for x in csv.DictReader(io.StringIO(testo)):
        if x["OBS_VALUE"] and x["PERS_EMPL_SIZE_CLASS"] in CLASSI:
            out.setdefault((x["ECON_ACTIVITY_NACE_2007"], x["PERS_EMPL_SIZE_CLASS"], x["TIME_PERIOD"]), {})[VOCI[x["DATA_TYPE"]]] = float(x["OBS_VALUE"])
    return out


def eurostat(codice):
    sez = next((s for a, b, s in SEZIONI if a <= int(codice[:2]) <= b), None)
    if not sez:
        return None, {}
    q = [("geo", "IT"), ("lang", "EN"), ("nace_r2", sez + codice), ("sinceTimePeriod", DAL)] + [("indic_sbs", k) for k in ES]
    j = json.loads(scarica(EUROSTAT + urllib.parse.urlencode(q), "application/json"))
    cat = lambda dim: j["dimension"][dim]["category"]
    nomi = cat("nace_r2").get("label", {})
    out, ind, tempi = {}, cat("indic_sbs")["index"], cat("time")["index"]
    for k, i in ind.items():            # restano >1 solo indic_sbs e time, in quest'ordine
        for t, p in tempi.items():
            v = j["value"].get(str(i * len(tempi) + p))
            if v is not None:
                out.setdefault(t, {})[ES[k]] = v * (1000 if k.endswith("MEUR") else 1)
    return nomi.get(sez + codice), out


def main(argv):
    codici = [re.sub(r"\D", "", a)[:4] for a in argv]
    if not codici or any(len(c) < 2 for c in codici):
        sys.exit(__doc__)
    for a, c in zip(argv, codici):
        if len(re.sub(r"\D", "", a)) > 4:
            print(f"ATTENZIONE: {a} non ha dati propri, sotto ci sono quelli del gruppo {c}, piu' ampio: dichiararlo nella fonte.")
    try:
        dati = istat(codici)
    except (OSError, KeyError) as e:   # HTTPError e timeout sono OSError; 404 = codice inesistente
        dati = {}
        print(f"ISTAT non disponibile o codice inesistente ({e}): solo totale Eurostat.")
    for c in codici:
        try:
            nome, es = eurostat(c)
        except (OSError, KeyError, ValueError) as e:
            nome, es = None, {}
            print(f"Eurostat non disponibile per {c} ({e}).")
        print(f"\n== ATECO 2007 {c} - {nome or 'descrizione n/d'} (% sul fatturato; ultime tre colonne: migliaia di euro e numero)")
        righe = [(t, s) for (k, s, t) in dati if k == c]
        if not righe and not es:
            print("Nessun dato. Il codice e' ATECO 2007? Dal 1/4/2025 le visure riportano ATECO 2025: serve la tavola di raccordo ISTAT.")
            continue
        print("anno  addetti        MOL  MOLrett      pers   materie   servizi   affitti  fatt/add  costo/dip    imprese")
        for t in sorted({t for t, _ in righe}):
            for s in CLASSI:
                if (c, s, t) in dati:
                    print(riga(t, CLASSI[s], dati[c, s, t]))
        for t in sorted(es):
            print(riga(t, "EUROSTAT", es[t]))


def test():
    r = indicatori({"fatt": 1000.0, "mol": 200.0, "pers": 300.0, "addetti": 12.0, "dip": 10.0})
    assert (r["mol"], r["pers"], r["costo_dip"]) == (20.0, 30.0, 30.0)
    assert r["mol_rett"] == 14.0 and round(r["fatt_add"], 1) == 83.3
    assert indicatori({"mol": 5.0})["mol"] is None and indicatori({"fatt": 10.0, "mol": 5.0})["mol_rett"] is None
    print("ok")


if __name__ == "__main__":
    test() if sys.argv[1:] == ["--test"] else main(sys.argv[1:])
