"""Piano di tesoreria a 12 mesi con DSCR prospettico (adeguati assetti, art. 3 CCII).

  python tesoreria.py modello -o tesoreria.json
  python tesoreria.py calcola tesoreria.json -o cartella/

gruppo di ogni voce: entrata | uscita | debito | finanza.
'finanza' = capitale versato e nuovi mutui o prestiti soci: entrano nella liquidita', mai nel DSCR.
'debito' = sole QUOTE CAPITALE verso banche e altri finanziatori; gli interessi vanno in 'uscita' (CNDCEC, approccio 1).
Importi IVA inclusa, nel mese in cui si muove il denaro. Lo scaduto va in una voce a parte, nei mesi di pagamento concordati.
"""
import argparse
import sys
from pathlib import Path

from foglio import Cartella, console_utf8, div, it, leggi_json, scrivi_json, tabella_md
from piano import TIPI

MESI = "gen feb mar apr mag giu lug ago set ott nov dic".split()


def modello():
    v = lambda n, g: {"nome": n, "gruppo": g, "valori": [0] * 12, "tipo": "", "fonte": ""}
    return {"azienda": "", "mese_inizio": "2027-01", "cassa_iniziale": None, "fido_accordato": 0,
            "voci": [v("Incassi da clienti: scadenzario", "entrata"), v("Incassi da nuove vendite", "entrata"), v("Fornitori: scaduto", "uscita"),
                     v("Fornitori correnti", "uscita"), v("Stipendi netti", "uscita"), v("F24 ritenute e contributi", "uscita"), v("IVA", "uscita"),
                     v("Imposte: saldo e acconti", "uscita"), v("Affitti e utenze", "uscita"), v("Interessi e commissioni bancarie", "uscita"), v("Mutui: quote capitale", "debito")]}


def calcola(src, cartella):
    d = leggi_json(src)
    err = []
    if not isinstance(d.get("cassa_iniziale"), (int, float)):
        err.append("cassa_iniziale: saldo dei conti alla data di partenza")
    for x in d["voci"]:
        if x.get("gruppo") not in ("entrata", "uscita", "debito", "finanza"):
            err.append(f"{x['nome']}: gruppo non valido")
        if len(x.get("valori", [])) != 12 or not all(isinstance(y, (int, float)) and y >= 0 for y in x["valori"]):
            err.append(f"{x['nome']}: servono 12 importi positivi (il segno lo dà il gruppo)")
        if x.get("tipo") not in TIPI or len(x.get("fonte", "")) < 5:
            err.append(f"{x['nome']}: tipo e fonte obbligatori")
    if err:
        print("TESORERIA INCOMPLETA:\n  - " + "\n  - ".join(err)); sys.exit(2)
    a, m = map(int, d["mese_inizio"].split("-"))
    col = [f"{MESI[(m - 1 + i) % 12]} {(a + (m - 1 + i) // 12) % 100}" for i in range(12)]
    out = Path(cartella); out.mkdir(parents=True, exist_ok=True)
    W = Cartella(out / "tesoreria-12-mesi.xlsx", ["Tesoreria"]); s = W["Tesoreria"]
    s.titolo(f"Piano di tesoreria {d.get('azienda', '')}", "Celle gialle modificabili. Importi IVA inclusa nel mese di movimento.")
    s.testata("PARTENZA", ["€"])
    cassa0 = s.riga("Liquidità iniziale", 1, lambda t, r: d["cassa_iniziale"], inp=True)[0]
    fido = s.riga("Fido accordato e disponibile", 1, lambda t, r: d.get("fido_accordato", 0), inp=True)[0]
    s.salta()
    T, nuova = {}, any(x["gruppo"] == "finanza" for x in d["voci"])
    for g, tit in (("entrata", "ENTRATE"), ("uscita", "USCITE OPERATIVE"), ("debito", "RIMBORSI DI CAPITALE"), ("finanza", "NUOVA FINANZA (FUORI DAL DSCR)")):
        if g == "finanza" and not nuova:
            T[g] = [0] * 12; continue
        s.testata(tit, col, "natura e fonte")
        rr = [s.riga(x["nome"], 12, lambda t, r: x["valori"][t], "eur", f"{x['tipo']}: {x['fonte']}", inp=True) for x in d["voci"] if x["gruppo"] == g]
        T[g] = s.riga("Totale " + tit.lower(), 12, lambda t, r: sum((q[t] for q in rr), 0), forte=True)
    s.testata("LIQUIDITÀ", col)
    net = s.riga("Flusso del mese", 12, lambda t, r: T["entrata"][t] - T["uscita"][t] - T["debito"][t] + T["finanza"][t])
    fin = s.riga("Liquidità a fine mese", 12, lambda t, r: (r[t - 1] if t else cassa0) + net[t], forte=True)
    marg = s.riga("Margine compreso il fido", 12, lambda t, r: fin[t] + fido)
    s.salta(); s.testata("DSCR PROSPETTICO", ["6 mesi", "12 mesi"], "(cassa iniziale + entrate - uscite) / quote capitale")
    som = lambda k, n: sum((T[k][i] for i in range(n)), 0)
    ds = s.riga("DSCR", 2, lambda t, r: div(cassa0 + som("entrata", (6, 12)[t]) - som("uscita", (6, 12)[t]), som("debito", (6, 12)[t])), "x", "CNDCEC, approccio 1; fidi esclusi", True)
    dn = s.riga("DSCR senza la cassa iniziale", 2, lambda t, r: div(som("entrata", (6, 12)[t]) - som("uscita", (6, 12)[t]), som("debito", (6, 12)[t])), "x", "la gestione da sola regge il debito?")
    W.chiudi()
    al = []
    neg = [col[i] for i in range(12) if fin[i].v < 0]
    oltre = [col[i] for i in range(12) if marg[i].v < 0]
    if oltre:
        al.append(("BLOCCANTE", f"Fabbisogno oltre il fido in {', '.join(oltre)}: massimo {it(-min(c.v for c in marg))} €."))
    elif neg:
        al.append(("ATTENZIONE", f"Liquidità negativa coperta dal fido in {', '.join(neg)}: verificare che il fido sia confermato e non a revoca."))
    for n, x in zip((6, 12), ds):
        if x.v is not None and x.v < 1:
            al.append(("ATTENZIONE", f"DSCR a {n} mesi {it(x.v, 'x')} senza contare la nuova finanza: in avvio o durante un investimento conta la liquidità mese per mese.") if nuova else
                      ("BLOCCANTE", f"DSCR a {n} mesi {it(x.v, 'x')}: flussi insufficienti a servire il debito."))
    for n, x, y in zip((6, 12), ds, dn):
        if x.v is not None and x.v >= 1 > y.v:
            al.append(("ATTENZIONE", f"DSCR a {n} mesi sopra 1 solo grazie alla cassa iniziale ({y.v:.2f} senza): la gestione non copre i rimborsi."))
    tab = tabella_md(["€"] + col, [(k, [c.v for c in x], "eur") for k, x in (("Entrate", T["entrata"]), ("Uscite operative", T["uscita"]), ("Rimborsi di capitale", T["debito"]), *([("Nuova finanza", T["finanza"])] if nuova else []), ("**Liquidità a fine mese**", fin))])
    ris = {"valori": {"cassa": {col[i]: c.v for i, c in enumerate(fin)}, "dscr": {"6m": ds[0].v, "12m": ds[1].v}, "dscr_senza_cassa": {"6m": dn[0].v, "12m": dn[1].v}}, "formati": {"dscr": "x", "dscr_senza_cassa": "x"},
           "tabelle": {"tesoreria": tab}, "allarmi": al}
    scrivi_json(out / "tesoreria.json", ris)
    print(tab, f"\n\nDSCR 6 mesi {it(ds[0].v, 'x')}, 12 mesi {it(ds[1].v, 'x')}")
    for z, x in al:
        print(f"[{z}] {x}")


if __name__ == "__main__":
    console_utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    m = s.add_parser("modello"); m.add_argument("-o", required=True)
    c = s.add_parser("calcola"); c.add_argument("file"); c.add_argument("-o", required=True)
    x = p.parse_args()
    if x.cmd == "modello":
        scrivi_json(x.o, modello()); print("Scritto", x.o)
    else:
        calcola(x.file, x.o)
