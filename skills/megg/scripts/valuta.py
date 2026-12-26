"""Valutazione d'azienda: DCF, misto patrimoniale-reddituale, multipli. Mostra un intervallo, non un numero solo.

  python valuta.py modello -o valutazione.json
  python valuta.py calcola valutazione.json --piano cartella/risultati.json -o cartella/

Ogni parametro porta tipo e fonte, come nel piano. Il giudizio di valore resta del perito.
"""
import argparse
import sys
from pathlib import Path

from foglio import C, Cartella, console_utf8, div, it, leggi_json, massimo, scrivi_json, tabella_md
from piano import TIPI

PAR = {"tasso_privo_rischio": ("Tasso privo di rischio (BTP 10 anni)", "pct"), "premio_mercato": ("Premio per il rischio di mercato", "pct"),
       "beta_unlevered": ("Beta senza debito del settore", "num"), "premio_dimensione": ("Premio dimensionale / specifico", "pct"),
       "costo_debito": ("Costo del debito lordo", "pct"), "peso_debito": ("Debito / (debito + equity) obiettivo", "pct"),
       "aliquota": ("Aliquota fiscale sul reddito operativo", "pct"), "g": ("Crescita perpetua", "pct"),
       "anni_avviamento": ("Anni di sovrareddito riconosciuti", "int"), "multiplo_ebitda_min": ("Multiplo EBITDA minimo", "num"),
       "multiplo_ebitda_max": ("Multiplo EBITDA massimo", "num"), "sconto_liquidita": ("Sconto per scarsa liquidità", "pct")}


def modello():
    q = {"v": None, "tipo": "", "fonte": ""}
    return {"azienda": "", "data_riferimento": "2025-12-31", "scopo": "", "parametri": {k: dict(q) for k in PAR},
            "rettifiche_patrimoniali": [{"nome": "Plusvalore immobile (al netto fiscalità latente)", "v": 0, "tipo": "", "fonte": ""}]}


def calcola(src, piano, cartella):
    d, p = leggi_json(src), leggi_json(piano)["valori"]
    err = [f"{k}: parametro mancante" for k in PAR if not isinstance(d["parametri"].get(k, {}).get("v"), (int, float))]
    for nome, x in [*d["parametri"].items(), *((r["nome"], r) for r in d["rettifiche_patrimoniali"])]:
        if x.get("tipo") not in TIPI or len(x.get("fonte", "")) < 5:
            err.append(f"{nome}: tipo e fonte obbligatori")
    if err:
        print("VALUTAZIONE INCOMPLETA:\n  - " + "\n  - ".join(err)); sys.exit(2)
    anni = list(p["ebitda"])
    N = len(anni) - 1
    g = lambda k, t: p[k][anni[t]]
    out = Path(cartella); out.mkdir(parents=True, exist_ok=True)
    W = Cartella(out / "valutazione.xlsx", ["Parametri", "DCF", "Patrimoniale", "Sintesi"])
    s = W["Parametri"]
    s.titolo("Parametri", "Celle gialle modificabili"); s.testata("", ["valore"], "natura e fonte")
    P = {k: s.riga(voce, 1, lambda t, r: d["parametri"][k]["v"], f, f"{d['parametri'][k]['tipo']}: {d['parametri'][k]['fonte']}", inp=True)[0] for k, (voce, f) in PAR.items()}
    s.salta(); s.testata("COSTO DEL CAPITALE", ["valore"])
    de = s.riga("Debito / equity", 1, lambda t, r: div(P["peso_debito"], 1 - P["peso_debito"]), "num")[0]
    beta = s.riga("Beta con debito (Hamada)", 1, lambda t, r: P["beta_unlevered"] * (1 + (1 - P["aliquota"]) * de), "num")[0]
    ke = s.riga("Costo dell'equity", 1, lambda t, r: P["tasso_privo_rischio"] + beta * P["premio_mercato"] + P["premio_dimensione"], "pct", forte=True)[0]
    wacc = s.riga("WACC", 1, lambda t, r: ke * (1 - P["peso_debito"]) + P["costo_debito"] * (1 - P["aliquota"]) * P["peso_debito"], "pct", forte=True)[0]
    if wacc.v - P["g"].v < 0.03:
        sys.exit(f"WACC {wacc.v:.1%} troppo vicino a g {P['g'].v:.1%}: il valore terminale esploderebbe. Rivedere i parametri.")

    s = W["DCF"]
    s.titolo("Flussi di cassa operativi attualizzati", "Dati dal business plan, scenario base"); s.testata("€", anni[1:])
    r = lambda voce, fn, forte=False, inp=False, f="eur": s.riga(voce, N, lambda t, _: fn(t + 1), f, forte=forte, inp=inp)
    ebit = r("EBIT", lambda t: g("ebit", t), inp=True)
    nopat = r("Imposte operative figurative", lambda t: 0 - massimo(ebit[t - 1], 0) * P["aliquota"])
    amm = r("Ammortamenti", lambda t: g("amm", t), inp=True)
    dccn = r("Variazione circolante e TFR", lambda t: g("ccn", t - 1) - g("ccn", t) + g("tfr", t) - g("tfr", t - 1), inp=True)
    cap = r("Investimenti", lambda t: -(g("capex", t) or 0), inp=True)
    fcff = r("Flusso di cassa operativo disponibile", lambda t: ebit[t - 1] + nopat[t - 1] + amm[t - 1] + dccn[t - 1] + cap[t - 1], True)
    att = r("Valore attuale", lambda t: fcff[t - 1] * div(1, (1 + wacc) ** t))
    s.salta(); s.testata("VALORE", ["€"])
    u = lambda voce, fn, forte=False, f="eur", nota="", inp=False: s.riga(voce, 1, lambda t, _: fn(), f, nota, forte, inp)[0]
    ccnN = u("Circolante ultimo anno", lambda: g("ccn", N), inp=True)
    norm = u("Flusso normalizzato per il valore terminale", lambda: (ebit[-1] + nopat[-1]) * (1 + P["g"]) - ccnN * P["g"], nota="investimenti = ammortamenti, circolante cresce a g")
    vt = u("Valore terminale attualizzato", lambda: div(norm, wacc - P["g"]) * div(1, (1 + wacc) ** N))
    ev = u("Valore operativo (enterprise value)", lambda: sum(att, 0) + vt, True)
    peso = u("Peso del valore terminale", lambda: div(vt, ev), f="pct", nota="oltre 75%: il valore dipende dal lungo periodo")
    pfn = u("Posizione finanziaria netta alla data di riferimento", lambda: g("pfn", 0), inp=True)
    eq = u("Valore del capitale (equity)", lambda: ev - pfn, True)

    def equity(w, gg):
        nn = (ebit[-1].v + nopat[-1].v) * (1 + gg) - ccnN.v * gg
        return sum(c.v / (1 + w) ** (i + 1) for i, c in enumerate(fcff)) + nn / (w - gg) / (1 + w) ** N - pfn.v
    assert abs(equity(wacc.v, P["g"].v) - eq.v) < 0.01
    dw, dg = [-.01, 0, .01], [-.005, 0, .005]
    griglia = [[equity(wacc.v + a, P["g"].v + b) for b in dg] for a in dw]
    s.salta(); s.testata("SENSIBILITÀ DEL VALORE DEL CAPITALE", [f"g {P['g'].v + b:.1%}" for b in dg], "valori fissati al calcolo")
    for a, riga in zip(dw, griglia):
        s.riga(f"WACC {wacc.v + a:.1%}", 3, lambda t, _: riga[t])

    s = W["Patrimoniale"]
    s.titolo("Patrimoniale rettificato e misto con avviamento", "Sovrareddito limitato nel tempo"); s.testata("", ["€"], "natura e fonte")
    pn = s.riga("Patrimonio netto contabile", 1, lambda t, _: g("pn", 0), inp=True)[0]
    ret = [s.riga(x["nome"], 1, lambda t, _: x["v"], "eur", f"{x['tipo']}: {x['fonte']}", inp=True)[0] for x in d["rettifiche_patrimoniali"]]
    K = s.riga("Patrimonio netto rettificato (K)", 1, lambda t, _: pn + sum(ret, 0), forte=True)[0]
    red = s.riga("Reddito medio normale (media utili di piano)", 1, lambda t, _: sum(g("utile", t) for t in range(1, N + 1)) / N, inp=True)[0]
    sov = s.riga("Sovrareddito (reddito - Ke x K)", 1, lambda t, _: red - ke * massimo(K, 0))[0]
    avv = s.riga("Avviamento (positivo o negativo)", 1, lambda t, _: sov * div(1 - (1 + ke) ** (0 - P["anni_avviamento"]), ke))[0]
    mis = s.riga("Valore misto", 1, lambda t, _: K + avv, forte=True)[0]

    s = W["Sintesi"]
    s.titolo("Intervallo di valore del capitale", "Prima e dopo lo sconto di liquidità"); s.testata("Metodo", ["minimo", "massimo"])
    piatti = [x for rr in griglia for x in rr]
    eb = C(g("ebitda", 0))
    met = {"DCF (griglia di sensibilità)": [C(min(piatti)), C(max(piatti))],
           "Misto patrimoniale-reddituale": [K * 1 if K.v < mis.v else mis * 1, mis * 1 if K.v < mis.v else K * 1],
           "Multiplo EBITDA storico": [eb * P["multiplo_ebitda_min"] - pfn, eb * P["multiplo_ebitda_max"] - pfn]}
    righe = [(k, s.riga(k, 2, lambda t, _: x[t])) for k, x in met.items()]
    sc = [(k + ", dopo sconto", s.riga(k + ", dopo sconto", 2, lambda t, _: x[t] * (1 - P["sconto_liquidita"]))) for k, x in righe]
    W.chiudi()
    al = []
    if peso.v and peso.v > .75:
        al.append(f"Valore terminale pari al {peso.v:.0%} del totale: il DCF poggia quasi solo sull'ultimo anno di piano.")
    mx, mn = max(x[1].v for _, x in righe), min(x[0].v for _, x in righe)
    if mn <= 0 or mx / mn > 2:
        al.append(f"Metodi molto distanti ({it(mn)} - {it(mx)} €): spiegare perché e scegliere il metodo principale, non fare la media.")
    if min(c.v for c in fcff) < 0:
        al.append("Almeno un anno con flusso operativo negativo: verificare che sia legato a investimenti di sviluppo.")
    tab = tabella_md(["Metodo", "Minimo, €", "Massimo, €"], [(k, [c.v for c in x], "eur") for k, x in righe + sc])
    par = "| Parametro | Valore | Natura | Fonte |\n|---|---|---|---|\n" + "\n".join(f"| {PAR[k][0]} | {it(P[k].v, PAR[k][1])} | {d['parametri'][k]['tipo']} | {d['parametri'][k]['fonte']} |" for k in PAR)
    val = {"wacc": wacc.v, "ke": ke.v, "ev": ev.v, "equity_dcf": eq.v, "pn_rettificato": K.v, "misto": mis.v, "peso_vt": peso.v}
    scrivi_json(out / "valutazione-risultati.json", {"valori": {k: {"v": x} for k, x in val.items()}, "formati": {"wacc": "pct", "ke": "pct", "peso_vt": "pct"},
                "tabelle": {"valutazione": tab, "parametri": par, "sensibilita_dcf": tabella_md(["WACC"] + [f"g {it(P['g'].v + b, 'pct')}" for b in dg], [(it(wacc.v + a, "pct"), x, "eur") for a, x in zip(dw, griglia)])}, "allarmi": al})
    print(f"Ke {ke.v:.2%}  WACC {wacc.v:.2%}  EV {it(ev.v)}  equity DCF {it(eq.v)}\n\n{tab}\n")
    for x in al:
        print("[ATTENZIONE]", x)


if __name__ == "__main__":
    console_utf8()
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = a.add_subparsers(dest="cmd", required=True)
    m = q.add_parser("modello"); m.add_argument("-o", required=True)
    c = q.add_parser("calcola"); c.add_argument("file"); c.add_argument("--piano", required=True); c.add_argument("-o", required=True)
    x = a.parse_args()
    if x.cmd == "modello":
        scrivi_json(x.o, modello()); print("Scritto", x.o)
    else:
        calcola(x.file, x.piano, x.o)
