"""Business plan: conto economico, stato patrimoniale e rendiconto collegati, con scenari e stress test.

  python piano.py modello [--startup] -o piano.json     schema da compilare, commentato
  python piano.py calcola piano.json -o cartella/ [--confronta altra/risultati.json]
                                                        produce business-plan.xlsx (formule vive), risultati.json, grafici

Per confrontare due piani (con e senza progetto, prima e dopo una leva) calcolarli in due cartelle
e passarli entrambi a documento.py: --dati con/risultati.json senza=senza/risultati.json

Il motore NON completa i buchi: se manca un'ipotesi o la sua fonte si ferma e la elenca.
Se la cassa va sotto zero lo mostra come fabbisogno non coperto, non lo nasconde con un debito fittizio.
"""
import argparse
import copy
import json
import re
import sys
from datetime import date
from pathlib import Path

from bilancio import DEB_FIN, VOCI, controlla
from foglio import (NAVY, TEAL, C, Cartella, Foglio, console_utf8, div, it, leggi_json, massimo, minimo, scegli,
                    scrivi_json, tabella_md)

IVA = {"vendite": "vendite", "materie": "materie", "servizi": "servizi", "affitti": "affitti e noleggi"}
TIPI = ("dato", "calcolato", "stimato", "ipotesi")
SHOCK = {"ricavi": ("Ricavi: variazione %", "pct"), "materie": ("Incidenza materie: punti %", "pct"),
         "costi_fissi": ("Servizi fissi e oneri: variazione %", "pct"), "dso": ("Giorni incasso: aggiunta", "gg"),
         "tassi": ("Tassi variabili: punti %", "pct")}
FOGLI = ["Sintesi", "Ipotesi", "Investimenti", "Debito", "Conto economico", "Imposte e PN", "Circolante",
         "Rendiconto", "Stato patrimoniale", "Indici", "Scenari", "Controlli"]
# chiave: (etichetta, formato, obbligatoria)
SEMPLICI = {
    "altri_ricavi": ("Altri ricavi", "eur", True),
    "materie_pct": ("Consumo materie / ricavi", "pct", True),
    "servizi_var_pct": ("Servizi variabili / ricavi", "pct", True),
    "servizi_fissi": ("Servizi fissi", "eur", True),
    "godimento": ("Affitti, leasing, noleggi", "eur", True),
    "oneri_diversi": ("Oneri diversi di gestione", "eur", True),
    "dso": ("Giorni incasso clienti", "gg", True),
    "dio": ("Giorni magazzino", "gg", True),
    "dpo": ("Giorni pagamento fornitori", "gg", True),
    "ammortamenti_esistenti": ("Ammortamenti su beni già iscritti", "eur", True),
    "ires": ("Aliquota IRES (o IRPEF media)", "pct", True),
    "irap": ("Aliquota IRAP", "pct2", True),
    "irap_indeducibili": ("Costi indeducibili IRAP", "eur", True),
    "variazioni_ires": ("Variazioni fiscali nette IRES", "eur", True),
    "limite_perdite": ("Limite uso perdite fiscali", "pct", True),
    "tfr_pct": ("Accantonamento TFR / costo personale", "pct", True),
    "tfr_uscite": ("TFR liquidato", "eur", True),
    "payout": ("Quota utili distribuita", "pct", True),
    "aumenti_capitale": ("Aumenti di capitale versati", "eur", True),
    "soci_versamenti": ("Finanziamenti soci: versamenti", "eur", True),
    "soci_rimborsi": ("Finanziamenti soci: rimborsi", "eur", True),
    "fidi": ("Utilizzo fidi a breve a fine anno", "eur", True),
    "tasso_fidi": ("Tasso sui fidi", "pct2", True),
    "altri_oneri_fin": ("Commissioni bancarie e altri oneri finanziari", "eur", True),
    "iva_recupero": ("IVA sugli investimenti recuperata entro l'anno (quota)", "pct", True),
    "altri_crediti": ("Altri crediti operativi", "eur", False),
    "altri_debiti": ("Altri debiti operativi (Erario, INPS, dipendenti)", "eur", False),
}


def prodotto(xs):
    o = 1
    for x in xs:
        o = x * o
    return o


def lista(v, n):
    v = v if isinstance(v, list) else [v] * n
    return v


def valida(d):
    """Elenca TUTTO cio' che manca, in una volta sola."""
    e, n = [], d.get("orizzonte")
    if not isinstance(n, int) or not 1 <= n <= 10:
        return ["orizzonte: numero di anni di piano (1-10)"]
    if not str(d.get("anno_base", "")).isdigit():
        return ["anno_base: ultimo anno chiuso (o anno prima dell'avvio per una start-up)"]
    ip = d.get("ipotesi", {})

    def num(nome, v, lung):
        for x in lista(v, lung):
            if isinstance(x, bool) or not isinstance(x, (int, float)):
                e.append(f"{nome}: valore non numerico {x!r}")
                return
        if isinstance(v, list) and len(v) != lung:
            e.append(f"{nome}: servono {lung} valori, trovati {len(v)}")

    def fonte(nome, x):
        if x.get("tipo") not in TIPI:
            e.append(f"{nome}: 'tipo' mancante")
        if len(str(x.get("fonte", "")).strip()) < 5:
            e.append(f"{nome}: 'fonte' mancante")

    def serie(nome, x):
        if "base" in x:
            num(nome + ".base", x["base"], 1)
            num(nome + ".crescita", x.get("crescita"), n)
        else:
            num(nome, x.get("v"), n)

    for k in ip:
        if k not in SEMPLICI and k not in ("ricavi", "personale", "investimenti", "finanziamenti", "contributi", "perdite_pregresse", "iva_correnti"):
            e.append(f"ipotesi.{k}: chiave sconosciuta")
    for k, (_, _, obbl) in SEMPLICI.items():
        if k not in ip:
            if obbl and not (k == "iva_recupero" and "iva_correnti" in ip):
                e.append(f"{k}: ipotesi mancante")
            continue
        serie(k, ip[k]); fonte(k, ip[k])
    nuova = "base" not in d and "storico" not in d
    if "iva_correnti" in ip:
        for k in IVA:
            num(f"iva_correnti.{k}", ip["iva_correnti"].get(k), 1)
        fonte("iva_correnti", ip["iva_correnti"])
        if "iva_recupero" in ip:
            e.append("iva_recupero: toglierla, con 'iva_correnti' il recupero lo calcola il motore")
    elif nuova and any(r.get("iva") for r in ip.get("investimenti", [])):
        e.append("iva_correnti: per una nuova impresa servono le aliquote su vendite, materie, servizi, affitti (0 dove non c'è IVA), al posto di 'iva_recupero'")
    if nuova:
        m = re.fullmatch(r"(\d{4})-(0[1-9]|1[0-2])", str(d.get("avvio", "")))
        if not m or int(m[1]) != int(d["anno_base"]) + 1:
            e.append(f"avvio: mese di apertura al pubblico, AAAA-MM, nel primo anno di piano ({int(d['anno_base']) + 1}). Contare lavori, autorizzazioni e delibera del mutuo")
        else:
            quota = (13 - int(m[2])) / 12
            for r in ip.get("ricavi", []):
                try:
                    q = [prodotto(lista(y, n)[t] for y in (r["capacita"].values() if isinstance(r["capacita"], dict) else [r["capacita"]])) for t in (0, 1)]
                except (KeyError, IndexError, TypeError):
                    continue
                if quota < 1 and q[0] > q[1] * quota * 1.15:
                    e.append(f"ricavi[{r.get('nome', '?')}].capacita: apertura {d['avvio']}, il primo anno vale {quota:.0%} di un anno intero ma la capacità è {q[0] / q[1]:.0%} del secondo: ridurre i giorni")
    if not ip.get("ricavi"):
        e.append("ricavi: serve almeno una linea di ricavo")
    for r in ip.get("ricavi", []):
        nm = f"ricavi[{r.get('nome', '?')}]"
        if "prezzo" in r:
            num(nm + ".prezzo", r["prezzo"], n)
            for k in ("saturazione",) if "capacita" in r else ("volume",):
                num(f"{nm}.{k}", r.get(k), n)
            for k, y in (r["capacita"] if isinstance(r.get("capacita"), dict) else {"": r["capacita"]} if "capacita" in r else {}).items():
                num(f"{nm}.capacita {k}".strip(), y, n)
        else:
            serie(nm, r)
        num(nm + ".costo_var_pct", r.get("costo_var_pct", 0), n)
        fonte(nm, r)
    for r in ip.get("personale", []):
        nm = f"personale[{r.get('ruolo', '?')}]"
        num(nm + ".fte", r.get("fte"), n); num(nm + ".costo", r.get("costo"), 1); num(nm + ".crescita", r.get("crescita", 0), n); fonte(nm, r)
    for r in ip.get("investimenti", []):
        nm = f"investimenti[{r.get('nome', '?')}]"
        num(nm, r.get("v"), n); num(nm + ".vita", r.get("vita"), 1); num(nm + ".iva", r.get("iva"), 1); fonte(nm, r)
        if isinstance(r.get("vita"), (int, float)) and 0 < r["vita"] < 1:
            e.append(nm + ".vita: almeno 1 anno, oppure 0 se non si ammortizza (cauzioni, terreni)")
    for r in ip.get("contributi", []):
        nm = f"contributi[{r.get('nome', '?')}]"
        num(nm, r.get("importo"), 1); num(nm + ".anno", r.get("anno"), 1); num(nm + ".vita", r.get("vita"), 1); fonte(nm, r)
    for r in ip.get("finanziamenti", []):
        nm = f"finanziamenti[{r.get('nome', '?')}]"
        fonte(nm, r); num(nm + ".tasso", r.get("tasso"), n)
        if "residuo" in r:
            num(nm + ".residuo", r["residuo"], 1)
            if "quote" in r:
                num(nm + ".quote", r["quote"], n)
            elif not r.get("anni_residui"):
                e.append(nm + ": indicare 'quote' (capitale per anno) o 'anni_residui'")
        else:
            for k in ("importo", "anno", "durata"):
                num(f"{nm}.{k}", r.get(k), 1)
            if r.get("mese") not in range(1, 13):
                e.append(nm + ".mese: mese di erogazione, da 1 a 12 (rate mensili, la prima un mese dopo)")
            if "rata_nell_anno" in r or "preammortamento" in r:
                e.append(nm + ": 'rata_nell_anno' e 'preammortamento' non esistono più, usare 'mese' e 'preammortamento_mesi'")
            if r.get("metodo", "francese") not in ("costante", "francese"):
                e.append(nm + ".metodo: 'costante' o 'francese'")
    if "perdite_pregresse" in ip:
        num("perdite_pregresse", ip["perdite_pregresse"].get("v"), 1); fonte("perdite_pregresse", ip["perdite_pregresse"])
    else:
        e.append("perdite_pregresse: ipotesi mancante (0 se non ce ne sono, dal quadro RS)")
    for s, x in d.get("scenari", {}).items():
        for k in x:
            if k not in SHOCK:
                e.append(f"scenari.{s}.{k}: chiave sconosciuta (ammesse: {', '.join(SHOCK)})")
    if d.get("base_natura", "consuntivo") not in ("consuntivo", "preconsuntivo"):
        e.append("base_natura: 'consuntivo' (bilancio approvato) o 'preconsuntivo' (stima dell'anno in chiusura)")
    if len(d.get("scenari", {})) < 1:
        e.append("scenari: serve almeno uno scenario avverso")
    return e


def rate_mensili(x, imp, dur, mese, pre, tassi):
    """Mutuo a rate mensili: restituisce fn(t, residuo di inizio anno + erogazioni) -> (quota capitale, interessi).
    La prima rata cade un mese dopo l'erogazione, o dopo i mesi di solo interessi."""
    totale = dur * 12
    trascorsi = lambda t: massimo(12 * (t - x["anno"] + 1) - mese, 0)
    pagate = lambda t: minimo(massimo(trascorsi(t) - pre, 0), totale)
    francese = x.get("metodo", "francese") == "francese"

    def anno(t, r):
        k, m, i = pagate(t) - pagate(t - 1), totale - pagate(t - 1), tassi(t) * (1 / 12)
        soli = minimo(trascorsi(t), pre) - minimo(trascorsi(t - 1), pre)
        if m.v <= 0:
            vq = vi = 0
        elif francese and i.v:
            vq = r.v * ((1 + i.v) ** k.v - 1) / ((1 + i.v) ** m.v - 1)
            vi = k.v * r.v * i.v / (1 - (1 + i.v) ** -m.v) - vq + r.v * i.v * soli.v
        else:
            vq = r.v * k.v / m.v
            vi = r.v * i.v * (k.v - k.v * (k.v - 1) / (2 * m.v) + soli.v)
        R, K, M, I, Z = r.f, k.f, m.f, i.f, soli.f
        lin = f"{R}*{K}/{M}", f"{R}*{I}*({K}-{K}*({K}-1)/(2*{M})+{Z})"
        fra = f"{R}*((1+{I})^{K}-1)/((1+{I})^{M}-1)", f"{K}*{R}*{I}/(1-(1+{I})^-{M})-{R}*((1+{I})^{K}-1)/((1+{I})^{M}-1)+{R}*{I}*{Z}"
        fq, fi = (f"IF({I}=0,{a},{b_})" for a, b_ in zip(lin, fra)) if francese else lin
        return C(vq, f"IF({M}<=0,0,{fq})"), C(vi, f"IF({M}<=0,0,{fi})")
    return anno


def calcola(d, percorso=None, scenario=1, extra=None):
    """Costruisce il modello. Restituisce (cartella, valori per chiave, formati)."""
    N, ip = d["orizzonte"], d["ipotesi"]
    n = N + 1  # colonna 0 = anno base
    a0 = int(d["anno_base"])
    et = [f"{a0}"] + [f"{a0 + t}P" for t in range(1, n)]
    b = {**{k: 0 for k in VOCI}, **d.get("base", {})}
    W = Cartella(percorso, FOGLI)
    nota = lambda x: f"{x['tipo']}: {x['fonte']}"
    V, F = {}, {}

    def reg(k, celle, f="eur"):
        V[k], F[k] = celle, f
        return celle
    W.voci = {}

    # ------------------------------------------------------------------ Ipotesi
    s = W["Ipotesi"]
    s.titolo("Ipotesi di piano", "Celle gialle modificabili: tutto il file si ricalcola. Colonna B: natura e fonte di ogni ipotesi.")
    scen = [("Base", {})] + [(k, v) for k, v in d["scenari"].items()]
    s.testata("SCENARIO ATTIVO", ["scelta"] + [f"{i + 1} {x[0]}" for i, x in enumerate(scen)], "1 = base")
    sel = s.riga("Numero dello scenario da applicare", 1, lambda t, r: scenario, "int", inp=True)[0]
    sh = {}
    for k, (voce, f) in SHOCK.items():
        s.col0 = 3
        riga = s.riga(voce, len(scen), lambda t, r, k=k: scen[t][1].get(k, 0), f, inp=True)
        s.r -= 1; s.col0 = 2
        extra_k = (extra or {}).get(k, 0)
        sh[k] = s.riga(voce, 1, lambda t, r: scegli(sel, riga) + extra_k if extra_k else scegli(sel, riga), f)[0]
    W.sel = sel
    s.salta()

    def serie(voce, x, f, base=None):
        if "base" in x:
            g = s.riga(voce + ": variazione annua", n, lambda t, r: None if t == 0 else lista(x["crescita"], N)[t - 1], "pct", nota(x), inp=True)
            return s.riga(voce, n, lambda t, r: x["base"] if t == 0 else r[t - 1] * (1 + g[t]), f)
        return s.riga(voce, n, lambda t, r: base if t == 0 else lista(x["v"], N)[t - 1], f, nota(x), inp=True)

    s.testata("RICAVI", et, "natura e fonte")
    linee, massimi, propri = [], [], []
    for x in ip["ricavi"]:
        if "prezzo" in x:
            p = s.riga(x["nome"] + ": prezzo medio", n, lambda t, r: None if t == 0 else lista(x["prezzo"], N)[t - 1], "num", nota(x), inp=True)
            if "capacita" in x:
                if isinstance(x["capacita"], dict):
                    fat = [s.riga(f"{x['nome']}: {k}", n, lambda t, r: None if t == 0 else lista(y, N)[t - 1], "num", "", inp=True) for k, y in x["capacita"].items()]
                    mx = s.riga(x["nome"] + ": quantità massima producibile", n, lambda t, r: None if t == 0 else prodotto(z[t] for z in fat), "num")
                else:
                    mx = s.riga(x["nome"] + ": quantità massima producibile", n, lambda t, r: None if t == 0 else lista(x["capacita"], N)[t - 1], "num", "", inp=True)
                sat = s.riga(x["nome"] + ": saturazione", n, lambda t, r: None if t == 0 else lista(x["saturazione"], N)[t - 1], "pct", "", inp=True)
                q = s.riga(x["nome"] + ": quantità", n, lambda t, r: None if t == 0 else mx[t] * sat[t], "num")
                massimi.append([None] + [p[t] * mx[t] for t in range(1, n)])
            else:
                q = s.riga(x["nome"] + ": quantità", n, lambda t, r: None if t == 0 else lista(x["volume"], N)[t - 1], "num", "", inp=True)
            linee.append(s.riga(x["nome"], n, lambda t, r: None if t == 0 else p[t] * q[t]))
        else:
            linee.append(serie(x["nome"], x, "eur"))
        if x.get("costo_var_pct"):
            cp = s.riga(x["nome"] + ": costo variabile proprio (collaboratori, provvigioni)", n, lambda t, r: None if t == 0 else lista(x["costo_var_pct"], N)[t - 1], "pct", "sui ricavi di questa sola linea", inp=True)
            propri.append(s.riga(x["nome"] + ": costo variabile", n, lambda t, r: None if t == 0 else linee[-1][t] * cp[t]))
    if len(massimi) == len(linee):
        reg("ricavi_max", s.riga("Ricavi massimi con questa capacità", n, lambda t, r: None if t == 0 else sum((x[t] for x in massimi), 0), forte=True))
    s.testata("COSTI, CIRCOLANTE, FISCO, FONTI", et, "natura e fonte")
    ric0 = b["ricavi"] or None
    acq0 = b["materie"] + b["servizi"] + b["godimento"]
    con0 = b["materie"] + b["var_rim_materie"]
    basi = {"altri_ricavi": b["altri_ricavi"] + b["incrementi_immob"] + b["var_rim_prodotti"], "materie_pct": con0 / ric0 if ric0 else None,
            "godimento": b["godimento"], "oneri_diversi": b["oneri_diversi"],
            "dso": b["crediti_clienti"] * 365 / ric0 if ric0 else None, "dio": b["rimanenze"] * 365 / con0 if con0 > 0 else None,
            "dpo": b["fornitori"] * 365 / acq0 if acq0 > 0 else None, "ammortamenti_esistenti": b["ammortamenti"],
            "fidi": sum(b[k] for k in ("banche_breve", "banche_ml", "altri_fin")) - sum(f["residuo"] for f in ip.get("finanziamenti", []) if "residuo" in f)}
    ip = dict(ip)
    ip.setdefault("altri_crediti", {"v": b["crediti_altri"] + b["crediti_soci"], "tipo": "ipotesi", "fonte": "costanti al valore dell'anno base (assunzione automatica)"})
    ip.setdefault("altri_debiti", {"v": b["debiti_trib_prev"] + b["debiti_altri"], "tipo": "ipotesi", "fonte": "costanti al valore dell'anno base (assunzione automatica)"})
    P = {}
    for k, (voce, f, _) in SEMPLICI.items():
        if k in ip:
            P[k] = serie(voce, ip[k], f, basi.get(k))
            reg("ip_" + k, P[k], f)
    if "iva_correnti" in ip:
        aliq = {k: s.riga(f"Aliquota IVA media: {voce}", 1, lambda t, r: ip["iva_correnti"][k], "pct", nota(ip["iva_correnti"]), inp=True)[0] for k, voce in IVA.items()}
    perd0 = s.riga("Perdite fiscali pregresse", 1, lambda t, r: ip["perdite_pregresse"]["v"], "eur", nota(ip["perdite_pregresse"]), inp=True)[0]
    s.testata("PERSONALE", et, "natura e fonte")
    pers, nondip = [], []
    for x in ip.get("personale", []):
        fte = s.riga(x["ruolo"] + ": addetti (FTE)", n, lambda t, r: None if t == 0 else lista(x["fte"], N)[t - 1], "num", nota(x), inp=True)
        g = s.riga(x["ruolo"] + ": variazione costo unitario", n, lambda t, r: None if t == 0 else lista(x.get("crescita", 0), N)[t - 1], "pct", "", inp=True)
        cu = s.riga(x["ruolo"] + ": costo azienda annuo unitario", n, lambda t, r: x["costo"] if t == 0 else r[t - 1] * (1 + g[t]))
        pers.append(s.riga(x["ruolo"] + ": costo totale", n, lambda t, r: None if t == 0 else fte[t] * cu[t]))
        if not x.get("dipendente", True):
            nondip.append(pers[-1])
    fuori_irap = s.riga("Compensi a non dipendenti (senza TFR, indeducibili IRAP)", n, lambda t, r: None if t == 0 else sum((x[t] for x in nondip), 0))

    # ------------------------------------------------------------- Investimenti
    s = W["Investimenti"]
    s.titolo("Investimenti, ammortamenti e contributi", "Quote costanti a partire dall'anno dell'investimento, anno intero")
    s.testata("INVESTIMENTI", et, "natura e fonte")
    cap, amm, ivac = [], [], []
    for x in ip.get("investimenti", []):
        ind = x.get("iva_indetraibile", 0)
        c = s.riga(x["nome"] + (": imponibile" if ind else ""), n, lambda t, r: None if t == 0 else lista(x["v"], N)[t - 1], "eur", nota(x), inp=True)
        if ind:
            ai = s.riga(x["nome"] + ": IVA indetraibile", 1, lambda t, r: ind, "pct", "entra nel costo", inp=True)[0]
            netto = c
            c = s.riga(x["nome"] + ": costo IVA compresa", n, lambda t, r: None if t == 0 else netto[t] * (1 + ai))
        vita = s.riga(x["nome"] + ": vita utile (anni)", 1, lambda t, r: x["vita"], "num", "", inp=True)[0]
        amm.append(s.riga(x["nome"] + ": ammortamento", n, lambda t, r: None if t == 0 else div(sum((c[j] for j in range(1, t + 1) if t - j < x["vita"]), 0), vita) if x["vita"] else 0))
        cap.append(c)
        al = s.riga(x["nome"] + ": aliquota IVA detraibile", 1, lambda t, r: x["iva"], "pct", "0 se non si recupera o non c'è", inp=True)[0]
        ivac.append(s.riga(x["nome"] + ": IVA da anticipare", n, lambda t, r: None if t == 0 else c[t] * al))
    capex = reg("capex", s.riga("Totale investimenti", n, lambda t, r: None if t == 0 else sum((c[t] for c in cap), 0), forte=True))
    ammn = s.riga("Ammortamenti su nuovi investimenti", n, lambda t, r: None if t == 0 else sum((a[t] for a in amm), 0), forte=True)
    reg("iva_inv", s.riga("IVA anticipata sugli investimenti", n, lambda t, r: None if t == 0 else sum((c[t] for c in ivac), 0)))
    s.salta()
    s.testata("CONTRIBUTI IN CONTO IMPIANTI", et, "metodo indiretto: risconto passivo")
    ci, cq = [], []
    for x in ip.get("contributi", []):
        inc = s.riga(x["nome"] + ": incasso", n, lambda t, r: x["importo"] if t == x["anno"] else (None if t == 0 else 0), "eur", nota(x), inp=True)
        ci.append(inc)
        cq.append(s.riga(x["nome"] + ": quota a conto economico", n, lambda t, r: None if t == 0 else div(inc[x["anno"]], x["vita"]) if x["anno"] <= t < x["anno"] + x["vita"] else 0))
    cinc = s.riga("Contributi incassati", n, lambda t, r: None if t == 0 else sum((c[t] for c in ci), 0))
    cquo = s.riga("Quota di competenza", n, lambda t, r: None if t == 0 else sum((c[t] for c in cq), 0))
    risc = s.riga("Risconto passivo a fine anno", n, lambda t, r: 0 if t == 0 else r[t - 1] + cinc[t] - cquo[t], forte=True)

    # ------------------------------------------------------------------- Debito
    s = W["Debito"]
    s.titolo("Piano dei finanziamenti", "Mutui nuovi a rate mensili, prima rata un mese dopo l'erogazione. Mutui esistenti: interessi sulla media tra inizio e fine anno")
    quote, res, inter, erog, prossime = [], [], [], [], []
    for x in ip.get("finanziamenti", []):
        s.testata(x["nome"], et, nota(x))
        fisso = x.get("tasso_fisso", False)
        ts = s.riga("Tasso contrattuale", n, lambda t, r: None if t == 0 else lista(x["tasso"], N)[t - 1], "pct2", "fisso" if fisso else "variabile", inp=True)
        if "residuo" in x:
            ini = s.riga("Debito residuo all'anno base", 1, lambda t, r: x["residuo"], inp=True)[0]
            if "quote" in x:
                qi = s.riga("Quote capitale da piano di ammortamento", n, lambda t, r: None if t == 0 else lista(x["quote"], N)[t - 1], inp=True)
                qf = lambda t: qi[t]
            else:
                an = s.riga("Anni residui", 1, lambda t, r: x["anni_residui"], "num", inp=True)[0]
                qf = lambda t: div(ini, an) if t <= x["anni_residui"] else C(0)
            er = lambda t: C(0)
        else:
            imp = s.riga("Importo", 1, lambda t, r: x["importo"], inp=True)[0]
            dur = s.riga("Durata del rimborso (anni)", 1, lambda t, r: x["durata"], "int", inp=True)[0]
            mese = s.riga("Mese di erogazione", 1, lambda t, r: x["mese"], "int", inp=True)[0]
            pre = s.riga("Mesi di solo interessi (preammortamento)", 1, lambda t, r: x.get("preammortamento_mesi", 0), "int", inp=True)[0]
            ini = C(0)
            anno = rate_mensili(x, imp, dur, mese, pre, lambda t: ts[min(t, N)] if fisso else ts[min(t, N)] + sh["tassi"])
            er = lambda t: imp * 1 if t == x["anno"] else C(0)
        R = s.blocco(n, [
            ("e", "Erogazione", lambda t, R: 0 if t == 0 else er(t), "eur", "", False, False),
            ("q", "Quota capitale rimborsata", lambda t, R: 0 if t == 0 else minimo(qf(t), R["r"][t - 1] + R["e"][t]) if "residuo" in x else anno(t, R["r"][t - 1] + R["e"][t])[0], "eur", "", False, False),
            ("r", "Debito residuo", lambda t, R: ini * 1 if t == 0 else R["r"][t - 1] + R["e"][t] - R["q"][t], "eur", "", True, False),
            ("i", "Interessi", lambda t, R: None if t == 0 else anno(t, R["r"][t - 1] + R["e"][t])[1] if "residuo" not in x else
                (ts[t] if fisso else ts[t] + sh["tassi"]) * (R["r"][t - 1] + R["e"][t] + R["r"][t]) * 0.5, "eur", "", False, False)])
        ultima = anno(n, R["r"][N])[0] if "residuo" not in x else R["q"][N] if "quote" in x else qf(n)
        prossime.append(s.riga("di cui in scadenza entro l'anno dopo", n, lambda t, r: minimo(R["q"][t + 1] if t < N else ultima, R["r"][t])))
        i = len(erog) + 1
        for k, c in (("erogato", R["e"]), ("quota", R["q"]), ("interessi", R["i"]), ("residuo", R["r"])):
            reg(f"mutuo{i}_{k}", c)
        erog.append(R["e"]); quote.append(R["q"]); res.append(R["r"]); inter.append(R["i"])
        s.salta()
    s.testata("TOTALE", et)
    tot = lambda L, t: sum((x[t] for x in L), 0)
    terog = s.riga("Erogazioni", n, lambda t, r: tot(erog, t))
    tquo = reg("rimborsi", s.riga("Rimborsi in linea capitale", n, lambda t, r: tot(quote, t)))
    tres = s.riga("Mutui e finanziamenti residui", n, lambda t, r: tot(res, t), forte=True)
    tbre = s.riga("di cui entro 12 mesi", n, lambda t, r: tot(prossime, t))
    soci = s.riga("Finanziamenti soci (infruttiferi)", n, lambda t, r: b["soci_fin"] if t == 0 else r[t - 1] + P["soci_versamenti"][t] - P["soci_rimborsi"][t])
    ifidi = s.riga("Interessi sui fidi", n, lambda t, r: None if t == 0 else (P["fidi"][t - 1] + P["fidi"][t]) * 0.5 * (P["tasso_fidi"][t] + sh["tassi"]))
    tint = s.riga("Oneri finanziari totali", n, lambda t, r: tot(inter, t) + ifidi[t] + P["altri_oneri_fin"][t] if t else None, forte=True)

    # ---------------------------------------------------------- Conto economico
    s = W["Conto economico"]
    s.titolo("Conto economico", f"{a0} {d.get('base_natura', 'consuntivo')}, anni con P = previsione")
    s.testata("€", et)
    def q(k, voce, fn, f="eur", forte=False, nt=""):
        W.voci[k] = voce
        return reg(k, s.riga(voce, n, fn, f, nt, forte), f)
    q("ricavi", "Ricavi", lambda t, r: b["ricavi"] if t == 0 else tot(linee, t) * (1 + sh["ricavi"]), forte=True)
    q("altri", "Altri ricavi e contributi", lambda t, r: basi["altri_ricavi"] if t == 0 else P["altri_ricavi"][t] + cquo[t])
    q("materie", "Consumo di materie e merci", lambda t, r: con0 if t == 0 else V["ricavi"][t] * (P["materie_pct"][t] + sh["materie"]))
    q("servizi", "Servizi", lambda t, r: b["servizi"] if t == 0 else V["ricavi"][t] * P["servizi_var_pct"][t] + tot(propri, t) * (1 + sh["ricavi"]) + P["servizi_fissi"][t] * (1 + sh["costi_fissi"]))
    q("godimento", "Godimento beni di terzi", lambda t, r: b["godimento"] if t == 0 else P["godimento"][t] * 1)
    q("oneri", "Oneri diversi di gestione", lambda t, r: b["oneri_diversi"] if t == 0 else P["oneri_diversi"][t] * (1 + sh["costi_fissi"]))
    q("va", "Valore aggiunto", lambda t, r: V["ricavi"][t] + V["altri"][t] - V["materie"][t] - V["servizi"][t] - V["godimento"][t] - V["oneri"][t], forte=True)
    q("personale", "Costo del personale", lambda t, r: b["personale"] if t == 0 else tot(pers, t))
    q("ebitda", "EBITDA", lambda t, r: V["va"][t] - V["personale"][t], forte=True)
    q("amm", "Ammortamenti (e accantonamenti a consuntivo)", lambda t, r: b["ammortamenti"] + b["accantonamenti"] if t == 0 else P["ammortamenti_esistenti"][t] + ammn[t])
    q("ebit", "EBIT", lambda t, r: V["ebitda"][t] - V["amm"][t], forte=True)
    q("oneri_fin", "Oneri finanziari netti", lambda t, r: b["oneri_fin"] - b["proventi_fin"] - b["utili_cambi"] - b["rettifiche_fin"] if t == 0 else tint[t] * 1)
    q("ebt", "Risultato ante imposte", lambda t, r: V["ebit"][t] - V["oneri_fin"][t])

    # ponytail: solo il primo scaglione, gli altri tre coprono 240 euro di base; nessun ragguaglio ad anno per chi parte in corso d'anno
    persone = re.sub(r"[^a-z]", "", str(d.get("azienda", {}).get("forma", "")).lower()) in ("snc", "sas", "ss")
    scaglione = lambda x: C((13000 if persone else 8000) if x.v <= 180759.91 else 0, f"IF({x.f}<=180759.91,{13000 if persone else 8000},0)")
    z = W["Imposte e PN"]
    z.titolo("Imposte e patrimonio netto", "Perdite fiscali utilizzate entro il limite; nessuna imposta anticipata iscritta (prudenza)")
    z.testata("IMPOSTE", et)
    T = z.blocco(n, [
        ("imp", "Imponibile IRES prima delle perdite", lambda t, R: None if t == 0 else V["ebt"][t] + P["variazioni_ires"][t], "eur", "", False, False),
        ("usa", "Perdite utilizzate", lambda t, R: None if t == 0 else minimo(R["per"][t - 1], massimo(R["imp"][t], 0) * P["limite_perdite"][t]), "eur", "", False, False),
        ("per", "Perdite riportabili a fine anno", lambda t, R: perd0 * 1 if t == 0 else R["per"][t - 1] - R["usa"][t] + massimo(0 - R["imp"][t], 0), "eur", "", False, False),
        ("ires", "IRES", lambda t, R: None if t == 0 else (massimo(R["imp"][t], 0) - R["usa"][t]) * P["ires"][t], "eur", "", False, False),
        ("birap", "Base IRAP prima della deduzione", lambda t, R: None if t == 0 else massimo(V["ebit"][t] + P["irap_indeducibili"][t] + fuori_irap[t], 0), "eur", "personale a tempo indeterminato dedotto", False, False),
        ("irap", "IRAP", lambda t, R: None if t == 0 else massimo(R["birap"][t] - scaglione(R["birap"][t]), 0) * P["irap"][t], "eur", "deduzione art. 11 c. 4-bis D.Lgs. 446/1997", False, False),
        ("tot", "Imposte di competenza", lambda t, R: b["imposte"] if t == 0 else R["ires"][t] + R["irap"][t], "eur", "", True, False),
        ("acc", "Acconti versati nell'anno (metodo storico)", lambda t, R: None if t == 0 else massimo(R["tot"][t - 1], 0), "eur", "", False, False),
        ("sal", "Saldo anno precedente (negativo = credito usato)", lambda t, R: None if t == 0 else R["deb"][t - 1] * 1, "eur", "", False, False),
        ("deb", "Debito (credito) per imposte a fine anno", lambda t, R: 0 if t == 0 else R["tot"][t] - R["acc"][t], "eur", "anno base: dentro altri debiti", True, False)])
    q("imposte", "Imposte", lambda t, r: T["tot"][t] * 1)
    q("utile", "Utile (perdita)", lambda t, r: V["ebt"][t] - V["imposte"][t], forte=True)
    z.salta()
    z.testata("PATRIMONIO NETTO", et)
    pn0 = b["capitale"] + b["riserve"] + b["utile_sp"]
    PNb = z.blocco(n, [
        ("aum", "Aumenti di capitale", lambda t, R: None if t == 0 else P["aumenti_capitale"][t] * 1, "eur", "", False, False),
        ("div", "Dividendi distribuiti", lambda t, R: None if t == 0 else P["payout"][t] * massimo(0, minimo(V["utile"][t - 1] * 0.95, R["pn"][t - 1] - R["cap"][t - 1])), "eur", "su utile anno prima, dopo 5% a riserva legale", False, False),
        ("cap", "Capitale sociale", lambda t, R: b["capitale"] if t == 0 else R["cap"][t - 1] + R["aum"][t], "eur", "", False, False),
        ("pn", "Patrimonio netto", lambda t, R: pn0 if t == 0 else R["pn"][t - 1] + V["utile"][t] + R["aum"][t] - R["div"][t], "eur", "", True, False)])
    V["pn"], F["pn"], V["capitale"], F["capitale"], V["dividendi"], F["dividendi"] = PNb["pn"], "eur", PNb["cap"], "eur", PNb["div"], "eur"

    # -------------------------------------------------------------- Circolante
    s = W["Circolante"]
    s.titolo("Capitale circolante", "Giorni calcolati su importi al netto IVA: un termine contrattuale di 60 gg con IVA 22% equivale a circa 73")
    s.testata("€", et)
    q("crediti", "Crediti verso clienti", lambda t, r: b["crediti_clienti"] if t == 0 else V["ricavi"][t] * (P["dso"][t] + sh["dso"]) * (1 / 365))
    q("rimanenze", "Rimanenze", lambda t, r: b["rimanenze"] if t == 0 else V["materie"][t] * P["dio"][t] * (1 / 365))
    q("acquisti", "Acquisti di beni e servizi", lambda t, r: acq0 if t == 0 else V["materie"][t] + V["rimanenze"][t] - V["rimanenze"][t - 1] + V["servizi"][t] + V["godimento"][t])
    q("fornitori", "Debiti verso fornitori", lambda t, r: b["fornitori"] if t == 0 else massimo(V["acquisti"][t], 0) * P["dpo"][t] * (1 / 365))
    if "iva_correnti" in ip:
        ivag = s.riga("IVA a debito della gestione corrente", n, lambda t, r: None if t == 0 else V["ricavi"][t] * aliq["vendite"] - (V["materie"][t] + V["rimanenze"][t] - V["rimanenze"][t - 1]) * aliq["materie"] - V["servizi"][t] * aliq["servizi"] - V["godimento"][t] * aliq["affitti"], nota="vendite meno acquisti: assorbe il credito sugli investimenti")
    civa = reg("iva_cred", s.riga("Credito IVA da recuperare a fine anno", n, lambda t, r: 0 if t == 0 else massimo(V["iva_inv"][t] - ivag[t], 0) if "iva_correnti" in ip else V["iva_inv"][t] * (1 - P["iva_recupero"][t]), nota="il resto l'anno dopo, con compensazione o rimborso", forte=True))
    ac0, ad0 = b["crediti_altri"] + b["crediti_soci"], b["debiti_trib_prev"] + b["debiti_altri"]
    q("altri_cred", "Altri crediti", lambda t, r: ac0 if t == 0 else P["altri_crediti"][t] * 1)
    q("altri_deb", "Altri debiti", lambda t, r: ad0 if t == 0 else P["altri_debiti"][t] * 1)
    q("ccn", "Capitale circolante netto operativo", lambda t, r: V["crediti"][t] + V["rimanenze"][t] + V["altri_cred"][t] - V["fornitori"][t] - V["altri_deb"][t], forte=True)
    q("tfr", "Fondo TFR", lambda t, r: b["tfr"] if t == 0 else massimo(r[t - 1] + (V["personale"][t] - fuori_irap[t]) * P["tfr_pct"][t] - P["tfr_uscite"][t], 0))

    # -------------------------------------------------------------- Rendiconto
    s = W["Rendiconto"]
    s.titolo("Rendiconto finanziario", "Metodo indiretto, schema coerente con OIC 10")
    s.testata("€", et)
    k0 = lambda fn: (lambda t, r: None if t == 0 else fn(t))
    q("rf_utile", "Utile (perdita)", k0(lambda t: V["utile"][t] * 1))
    q("rf_amm", "Ammortamenti", k0(lambda t: V["amm"][t] * 1))
    q("rf_tfr", "Variazione TFR", k0(lambda t: V["tfr"][t] - V["tfr"][t - 1]))
    q("rf_contr", "Storno contributi di competenza (non monetari)", k0(lambda t: 0 - cquo[t]))
    q("rf_ccn", "Variazione del circolante", k0(lambda t: V["ccn"][t - 1] - V["ccn"][t]))
    q("rf_imp", "Variazione debiti per imposte", k0(lambda t: T["deb"][t] - T["deb"][t - 1]))
    q("fco", "A. Flusso della gestione operativa", k0(lambda t: V["rf_utile"][t] + V["rf_amm"][t] + V["rf_tfr"][t] + V["rf_contr"][t] + V["rf_ccn"][t] + V["rf_imp"][t]), forte=True)
    q("rf_capex", "Investimenti", k0(lambda t: 0 - capex[t]))
    q("rf_cinc", "Contributi in conto impianti incassati", k0(lambda t: cinc[t] * 1))
    q("rf_iva", "IVA sugli investimenti: anticipo e recupero", k0(lambda t: civa[t - 1] - civa[t]), nt="fuori dal DSCR: non misura la gestione")
    q("fci", "B. Flusso dell'attività di investimento", k0(lambda t: V["rf_capex"][t] + V["rf_cinc"][t] + V["rf_iva"][t]), forte=True)
    q("rf_erog", "Nuovi finanziamenti", k0(lambda t: terog[t] * 1))
    q("rf_quote", "Rimborso finanziamenti", k0(lambda t: 0 - tquo[t]))
    q("rf_fidi", "Variazione fidi a breve", k0(lambda t: P["fidi"][t] - P["fidi"][t - 1]))
    q("rf_soci", "Finanziamenti soci netti", k0(lambda t: soci[t] - soci[t - 1]))
    q("rf_aum", "Aumenti di capitale", k0(lambda t: PNb["aum"][t] * 1))
    q("rf_div", "Dividendi", k0(lambda t: 0 - PNb["div"][t]))
    q("fcf", "C. Flusso dell'attività di finanziamento", k0(lambda t: V["rf_erog"][t] + V["rf_quote"][t] + V["rf_fidi"][t] + V["rf_soci"][t] + V["rf_aum"][t] + V["rf_div"][t]), forte=True)
    q("variazione", "Variazione della liquidità (A+B+C)", k0(lambda t: V["fco"][t] + V["fci"][t] + V["fcf"][t]))
    q("cassa", "Liquidità finale (negativa = fabbisogno non coperto)", lambda t, r: b["liquidita"] if t == 0 else r[t - 1] + V["variazione"][t], forte=True)

    # ------------------------------------------------------ Stato patrimoniale
    s = W["Stato patrimoniale"]
    s.titolo("Stato patrimoniale", "La liquidità arriva dal rendiconto: la quadratura è una verifica, non un'imposizione")
    s.testata("ATTIVO", et)
    q("immob", "Immobilizzazioni materiali e immateriali", lambda t, r: b["immob_immateriali"] + b["immob_materiali"] if t == 0 else r[t - 1] + capex[t] - V["amm"][t])
    q("immob_fin", "Immobilizzazioni finanziarie", lambda t, r: b["immob_finanziarie"] if t == 0 else r[t - 1] * 1)
    q("sp_rim", "Rimanenze", lambda t, r: V["rimanenze"][t] * 1)
    q("sp_cred", "Crediti verso clienti", lambda t, r: V["crediti"][t] * 1)
    q("sp_altri", "Altri crediti e ratei", lambda t, r: V["altri_cred"][t] + b["ratei_attivi"])
    q("sp_cimp", "Crediti per imposte", lambda t, r: massimo(0 - T["deb"][t], 0))
    q("sp_iva", "Credito IVA su investimenti", lambda t, r: civa[t] * 1)
    q("liquidita", "Liquidità e attività finanziarie correnti", lambda t, r: massimo(V["cassa"][t], 0) + b["attivita_fin"])
    q("attivo", "Totale attivo", lambda t, r: sum((V[k][t] for k in ("immob", "immob_fin", "sp_rim", "sp_cred", "sp_altri", "sp_cimp", "sp_iva", "liquidita")), 0), forte=True)
    s.salta()
    s.testata("PASSIVO", et)
    q("sp_pn", "Patrimonio netto", lambda t, r: V["pn"][t] * 1, forte=True)
    q("sp_fondi", "Fondi rischi e oneri", lambda t, r: b["fondi_rischi"] if t == 0 else r[t - 1] * 1)
    q("sp_tfr", "TFR", lambda t, r: V["tfr"][t] * 1)
    q("sp_mloltre", "Finanziamenti oltre 12 mesi", lambda t, r: tres[t] - tbre[t])
    q("sp_mlentro", "Finanziamenti entro 12 mesi", lambda t, r: tbre[t] * 1)
    q("sp_fidi", "Fidi a breve", lambda t, r: P["fidi"][t] * 1)
    q("sp_soci", "Finanziamenti soci", lambda t, r: soci[t] * 1)
    q("scoperto", "FABBISOGNO NON COPERTO", lambda t, r: massimo(0 - V["cassa"][t], 0), nt="deve essere zero in un piano sostenibile")
    q("sp_forn", "Debiti verso fornitori", lambda t, r: V["fornitori"][t] * 1)
    q("sp_altrid", "Altri debiti e ratei", lambda t, r: V["altri_deb"][t] + b["ratei_passivi"])
    q("sp_dimp", "Debiti per imposte", lambda t, r: massimo(T["deb"][t], 0))
    q("sp_risc", "Risconti su contributi", lambda t, r: risc[t] * 1)
    q("passivo", "Totale passivo", lambda t, r: sum((V[k][t] for k in ("sp_pn", "sp_fondi", "sp_tfr", "sp_mloltre", "sp_mlentro", "sp_fidi", "sp_soci", "scoperto", "sp_forn", "sp_altrid", "sp_dimp", "sp_risc")), 0), forte=True)
    q("sbilancio", "Verifica: attivo - passivo", lambda t, r: V["attivo"][t] - V["passivo"][t], "num")

    # ------------------------------------------------------------------ Indici
    s = W["Indici"]
    s.titolo("Indici e sostenibilità del debito", "n.d. = denominatore nullo o negativo")
    s.testata("", et, "formula")
    q("crescita", "Crescita dei ricavi", lambda t, r: None if t == 0 else div(V["ricavi"][t] - V["ricavi"][t - 1], V["ricavi"][t - 1]), "pct")
    q("ebitda_margin", "EBITDA margin", lambda t, r: div(V["ebitda"][t], V["ricavi"][t]), "pct", nt="EBITDA / ricavi")
    q("ros", "ROS", lambda t, r: div(V["ebit"][t], V["ricavi"][t]), "pct", nt="EBIT / ricavi")
    q("roe", "ROE", lambda t, r: div(V["utile"][t], V["pn"][t]), "pct", nt="utile / PN")
    q("equity_ratio", "Autonomia finanziaria", lambda t, r: div(V["pn"][t], V["attivo"][t]), "pct", nt="PN / attivo")
    q("pfn", "Posizione finanziaria netta", lambda t, r: tres[t] + P["fidi"][t] + soci[t] + V["scoperto"][t] - V["liquidita"][t], nt="positiva = debito; soci inclusi")
    q("pfn_ebitda", "PFN / EBITDA", lambda t, r: div(V["pfn"][t], V["ebitda"][t]), "x")
    q("pfn_pn", "PFN / PN", lambda t, r: div(V["pfn"][t], V["pn"][t]), "x")
    q("icr", "EBITDA / oneri finanziari", lambda t, r: div(V["ebitda"][t], V["oneri_fin"][t]), "x")
    q("servizio", "Servizio del debito (capitale + interessi)", lambda t, r: None if t == 0 else tquo[t] + V["oneri_fin"][t])
    q("dscr", "DSCR", lambda t, r: None if t == 0 else div(V["fco"][t] + V["oneri_fin"][t], V["servizio"][t]), "x", nt="(flusso operativo + oneri fin.) / servizio; investimenti esclusi", forte=True)
    mant = [c for c, x in zip(cap, ip.get("investimenti", [])) if x.get("mantenimento")]
    q("dscr_mant", "DSCR dopo gli investimenti di mantenimento", lambda t, r: None if t == 0 else div(V["fco"][t] + V["oneri_fin"][t] - tot(mant, t), V["servizio"][t]), "x", nt="solo gli investimenti marcati 'mantenimento'")
    q("dscr_eba", "EBITDA / servizio del debito (EBA)", lambda t, r: None if t == 0 else div(V["ebitda"][t], V["servizio"][t]), "x", nt="ignora imposte e circolante")
    corr = lambda t: V["sp_rim"][t] + V["sp_cred"][t] + V["sp_altri"][t] + V["sp_cimp"][t] + V["sp_iva"][t] + V["liquidita"][t]
    q("current", "Current ratio", lambda t, r: div(corr(t), V["sp_mlentro"][t] + V["sp_fidi"][t] + V["scoperto"][t] + V["sp_forn"][t] + V["sp_altrid"][t] + V["sp_dimp"][t]), "x", nt="attivo corrente / passività correnti")
    fissi = lambda t: P["servizi_fissi"][t] * (1 + sh["costi_fissi"]) + V["godimento"][t] + V["oneri"][t] + V["personale"][t] + V["amm"][t] + V["oneri_fin"][t] - V["altri"][t]
    base_p = lambda t: V["oneri_fin"][t] + P["irap_indeducibili"][t] + fuori_irap[t]  # a utile zero la base IRAP e' questa piu' l'IRAP stessa
    irap_p = lambda t: massimo(base_p(t) - scaglione(base_p(t)), 0) * div(P["irap"][t], 1 - P["irap"][t])
    q("bep", "Ricavi di pareggio (dopo l'IRAP)", lambda t, r: None if t == 0 else div(fissi(t) + irap_p(t), 1 - P["materie_pct"][t] - sh["materie"] - P["servizi_var_pct"][t] - (div(tot(propri, t), tot(linee, t)) if propri else 0)), nt="(costi fissi + IRAP) / margine di contribuzione %; IRES esclusa")
    q("margine_sicurezza", "Margine di sicurezza sui ricavi", lambda t, r: None if t == 0 else div(V["ricavi"][t] - V["bep"][t], V["ricavi"][t]), "pct", nt="calo dei ricavi che azzera l'utile")
    return W, V, F, et


def valori(d, scenario=1, extra=None):
    _, V, _, _ = calcola(d, None, scenario, extra)
    return {k: [c.v for c in x] for k, x in V.items()}


def cassa_ok(v): return min(v["cassa"][1:]) >= 0
def avvio(v): return not v["ricavi"][0]  # nuova impresa: nel primo anno il DSCR non dice nulla sulla tenuta
def dscr_ok(v): return min((x for x in v["dscr"][2 if avvio(v) else 1:] if x is not None), default=1) >= 1


def limite(d, chiave, massimo_shock, tenuta):
    """Shock piu' forte prima che 'tenuta' ceda (bisezione). None = cede gia' nel caso base; massimo = regge sempre."""
    if not tenuta(valori(d)):
        return None
    if tenuta(valori(d, extra={chiave: massimo_shock})):
        return massimo_shock
    a, c = 0.0, massimo_shock
    for _ in range(18):
        m = (a + c) / 2
        a, c = (m, c) if tenuta(valori(d, extra={chiave: m})) else (a, m)
    return a


def sensibilita(d):
    """Peggiora del 10% un'ipotesi alla volta: ordina quali vanno validate per prime."""
    N, base, o = d["orizzonte"], valori(d), []

    def prova(nome, modifica):
        x = copy.deepcopy(d)
        modifica(x["ipotesi"])
        v = valori(x)
        o.append((nome, v["cassa"][-1] - base["cassa"][-1], v["ebitda"][-1] - base["ebitda"][-1]))

    def scala(x, k, f):
        x[k] = [y * f for y in lista(x[k], N)] if k in ("v", "prezzo") else x[k] * f
    for i, r in enumerate(d["ipotesi"]["ricavi"]):
        k = "prezzo" if "prezzo" in r else "base" if "base" in r else "v"
        prova(f"Ricavi: {r['nome']} -10%", lambda ip: scala(ip["ricavi"][i], k, 0.9))
    for i, r in enumerate(d["ipotesi"].get("personale", [])):
        prova(f"Costo personale: {r['ruolo']} +10%", lambda ip: scala(ip["personale"][i], "costo", 1.1))
    for i, r in enumerate(d["ipotesi"].get("investimenti", [])):
        prova(f"Investimento: {r['nome']} +10%", lambda ip: scala(ip["investimenti"][i], "v", 1.1))
    for k in ("materie_pct", "servizi_var_pct", "servizi_fissi", "godimento", "oneri_diversi", "dso", "dio", "dpo"):
        x = d["ipotesi"][k]
        f = 0.9 if k == "dpo" else 1.1
        prova(f"{SEMPLICI[k][0]} {'-' if f < 1 else '+'}10%", lambda ip: scala(ip[k], "base" if "base" in x else "v", f))
    return sorted((x for x in o if abs(x[1]) >= 1), key=lambda x: -abs(x[1]))


def elenco_ipotesi(d):
    N, o = d["orizzonte"], []

    def testo(v, f):
        v = lista(v, N)
        f = "pct2" if f == "pct" else f
        return it(v[0], f) if len(set(v)) == 1 else " · ".join(it(x, f) for x in v)
    ip = d["ipotesi"]
    for r in ip["ricavi"]:
        t = f"prezzo {testo(r['prezzo'], 'num')}; " + (f"massimo {' × '.join(k + ' ' + testo(y, 'num') for k, y in r['capacita'].items()) if isinstance(r['capacita'], dict) else testo(r['capacita'], 'num')}, saturazione {testo(r['saturazione'], 'pct')}" if "capacita" in r else f"quantità {testo(r['volume'], 'num')}") if "prezzo" in r else \
            f"base {it(r['base'])}, var. {testo(r['crescita'], 'pct')}" if "base" in r else testo(r["v"], "eur")
        if r.get("costo_var_pct"):
            t += f"; costo proprio {testo(r['costo_var_pct'], 'pct')}"
        o.append(("Ricavi: " + r["nome"], t, r))
    for k, (voce, f, _) in SEMPLICI.items():
        if k in ip:
            x = ip[k]
            o.append((voce, f"base {it(x['base'], f)}, var. {testo(x['crescita'], 'pct')}" if "base" in x else testo(x["v"], f), x))
        elif k == "iva_recupero":
            o.append(("Aliquote IVA medie", ", ".join(f"{voce_} {it(ip['iva_correnti'][j], 'pct2')}" for j, voce_ in IVA.items()), ip["iva_correnti"]))
        else:
            o.append((voce, "costante al dato base", {"tipo": "ipotesi", "fonte": "assunzione automatica del modello"}))
    for r in ip.get("personale", []):
        o.append(("Personale: " + r["ruolo"], f"FTE {testo(r['fte'], 'num')}; costo {it(r['costo'])}, var. annua {testo(r.get('crescita', 0), 'pct')}", r))
    for r in ip.get("investimenti", []):
        o.append(("Investimento: " + r["nome"], f"{testo(r['v'], 'eur')}{' + IVA detraibile ' + it(r['iva'], 'pct2') if r['iva'] else ' + IVA indetraibile ' + it(r['iva_indetraibile'], 'pct2') if r.get('iva_indetraibile') else ', nessuna IVA'}; {('vita ' + str(r['vita']) + ' anni') if r['vita'] else 'non si ammortizza'}{'; mantenimento' if r.get('mantenimento') else ''}", r))
    for r in ip.get("contributi", []):
        o.append(("Contributo: " + r["nome"], f"{it(r['importo'])} nell'anno {r['anno']}", r))
    for r in ip.get("finanziamenti", []):
        o.append(("Finanziamento: " + r["nome"], (f"residuo {it(r['residuo'])}" if "residuo" in r else f"{it(r['importo'])}, {r['durata']} anni di rate mensili, erogato {r['mese']:02d}/{int(d['anno_base']) + r['anno']}, {r.get('preammortamento_mesi', 0)} mesi di solo interessi") + f", tasso {testo(r['tasso'], 'pct')}", r))
    o.append(("Perdite fiscali pregresse", it(ip["perdite_pregresse"]["v"]), ip["perdite_pregresse"]))
    return o


def allarmi(d, v, et):
    o, n = [], len(et)
    neg = [et[t] for t in range(1, n) if v["cassa"][t] < 0]
    if neg:
        o.append(("BLOCCANTE", f"Cassa negativa in {', '.join(neg)}: fabbisogno massimo {it(-min(v['cassa'][1:]))} €. Il piano non è finanziato."))
    if d.get("base_natura") == "preconsuntivo":
        o.append(("QUALITÀ DATI", f"L'anno base {et[0]} è un preconsuntivo stimato, non un bilancio approvato: sostituirlo appena disponibile."))
    iva = sum(v["iva_inv"][1:])
    if iva:
        o.append(("ATTENZIONE", f"IVA sugli investimenti da anticipare: {it(iva)} €. Il picco dentro l'anno si vede solo nella tesoreria mensile." + (f" A fine {et[1]} restano da recuperare {it(v['iva_cred'][1])} €." if v["iva_cred"][1] else "")))
    if "avvio" in d:
        a, m = map(int, d["avvio"].split("-"))
        oggi = date.today()
        if (a - oggi.year) * 12 + m - oggi.month < 4:
            o.append(("PLAUSIBILITÀ", f"Apertura {m:02d}/{a} a meno di quattro mesi da oggi: spiegare perché locale, lavori, autorizzazioni e mutuo sono già pronti, oppure spostarla."))
        if any(f.get("anno") == 1 and f.get("mese", 0) > m for f in d["ipotesi"].get("finanziamenti", [])):
            o.append(("ATTENZIONE", f"Un finanziamento arriva dopo l'apertura ({m:02d}/{a}): chi paga i lavori nel frattempo?"))
        if m > 1 and any("capacita" not in r for r in d["ipotesi"]["ricavi"]):
            o.append(("ATTENZIONE", f"Apertura {m:02d}/{a}: controllare che ricavi e costi di {et[1]} coprano solo {13 - m} mesi."))
    fm = re.sub(r"[^a-z]", "", str(d.get("azienda", {}).get("forma", "")).lower())
    # minimo legale: art. 2327 c.c. per spa e sapa, art. 2463 per srl (chi parte sotto 10.000, srls comprese, ha minimo 1 euro)
    minimo_cap, norma = (50000, "2447") if fm in ("spa", "sapa") else (10000 if v["capitale"][0] >= 10000 or not v["ricavi"][0] and fm != "srls" else 1, "2482-ter") if fm[:3] == "srl" else (None, "")
    for t in range(1, n):
        x = v["dscr"][t]
        if x is not None and x < 1:
            o.append(("BLOCCANTE", f"{et[t]}: DSCR {it(x, 'x')}, la gestione non copre il servizio del debito."))
        elif x is not None and x < 1.1:
            o.append(("ATTENZIONE", f"{et[t]}: DSCR {it(x, 'x')}, margine sottile."))
        if x is not None and x >= 1 and v["dscr_eba"][t] is not None and v["dscr_eba"][t] < 1:
            o.append(("ATTENZIONE", f"{et[t]}: DSCR {it(x, 'x')} ma l'EBITDA {'è negativo' if v['ebitda'][t] <= 0 else 'copre solo il ' + it(v['dscr_eba'][t], 'pct') + ' delle rate'}. La differenza viene da voci non ancora pagate: TFR {it(v['rf_tfr'][t])} €, circolante {it(v['rf_ccn'][t])} €, imposte {it(v['rf_imp'][t])} €. Dirlo così nella relazione."))
        oltre = v["capitale"][t] - v["pn"][t] > v["capitale"][t] / 3
        if minimo_cap and oltre and v["pn"][t] < minimo_cap:
            o.append(("BLOCCANTE", f"{et[t]}: patrimonio netto {it(v['pn'][t])} €, sotto il capitale minimo di {it(minimo_cap)} € per perdite: art. {norma} c.c., assemblea senza indugio."))
        elif v["pn"][t] < 0:
            o.append(("BLOCCANTE", f"{et[t]}: patrimonio netto negativo ({it(v['pn'][t])} €)."))
        elif minimo_cap and oltre:
            o.append(("ATTENZIONE", f"{et[t]}: perdite oltre un terzo del capitale: artt. 2482-bis / 2446 c.c."))
        if v["oneri_fin"][t] > 0.3 * max(v["ebitda"][t], 0):
            o.append(("ATTENZIONE", f"{et[t]}: oneri finanziari oltre il 30% dell'EBITDA: verificare la deducibilità (art. 96 TUIR, dal 2027 art. 105 D.Lgs. 117/2026), il modello li deduce per intero."))
        if v["crescita"][t] is not None and v["ricavi"][0] and v["crescita"][t] > 0.2:
            o.append(("PLAUSIBILITÀ", f"{et[t]}: ricavi {v['crescita'][t]:+.0%}. Servono contratti, ordini o capacità produttiva a supporto."))
    if v["ebitda_margin"][0] is not None and v["ebitda_margin"][-1] is not None and v["ebitda_margin"][-1] - v["ebitda_margin"][0] > 0.05:
        o.append(("PLAUSIBILITÀ", f"EBITDA margin da {it(v['ebitda_margin'][0], 'pct')} a {it(v['ebitda_margin'][-1], 'pct')}: spiegare con quali azioni, non solo con la crescita."))
    if "ricavi_max" in v and v["bep"][-1] is not None and v["bep"][-1] > v["ricavi_max"][-1]:
        o.append(("BLOCCANTE", f"Pareggio a {it(v['bep'][-1])} € contro ricavi massimi di {it(v['ricavi_max'][-1])} €: con questa capacità il progetto non può andare in utile."))
    b = v["ip_dso"]
    if v["ricavi"][0] and b[0] - min(b[1:]) > 10:
        o.append(("PLAUSIBILITÀ", f"Incassi accelerati di {b[0] - min(b[1:]):.0f} giorni rispetto allo storico: è cassa creata per ipotesi."))
    b = v["ip_dpo"]
    if v["ricavi"][0] and max(b[1:]) - b[0] > 10:
        o.append(("PLAUSIBILITÀ", f"Pagamenti ai fornitori allungati di {max(b[1:]) - b[0]:.0f} giorni: verificare D.Lgs. 231/2002 e accordi scritti."))
    el = [x[2]["tipo"] for x in elenco_ipotesi(d)]
    deboli = sum(x in ("stimato", "ipotesi") for x in el) / len(el)
    if deboli > 0.5:
        o.append(("QUALITÀ DATI", f"{deboli:.0%} delle ipotesi è stimato o assunto: piano utilizzabile come bozza interna, da validare con il cliente prima di darlo a terzi."))
    return o


def grafici(v, et, d):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8A94AD"})
    mig = lambda x: [y / 1000 for y in x]
    x = range(len(et))
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
    ax[0].bar([i - .2 for i in x], mig(v["ricavi"]), .4, color=NAVY, label="Ricavi")
    ax[0].bar([i + .2 for i in x], mig(v["ebitda"]), .4, color=TEAL, label="EBITDA")
    ax[0].set_title("Ricavi ed EBITDA (migliaia di €)", loc="left", fontweight="bold", color=NAVY)
    ax[1].bar(x, mig(v["cassa"]), .5, color=[TEAL if y >= 0 else "#C0392B" for y in v["cassa"]])
    ax[1].set_title("Liquidità a fine anno (migliaia di €)", loc="left", fontweight="bold", color=NAVY)
    for a in ax:
        a.set_xticks(list(x), et); a.axhline(0, color="#8A94AD", lw=.8); a.tick_params(length=0)
        a.yaxis.set_major_formatter(lambda y, _: it(y))
    ax[0].legend(frameon=False, ncol=2, loc="upper left", bbox_to_anchor=(0, -0.1))
    fig.tight_layout()
    fig.savefig(d / "grafico-sintesi.png", dpi=200)
    plt.close(fig)


def esegui(src, cartella, confronta=None):
    d = leggi_json(src)
    if d.get("storico"):
        st = leggi_json(Path(src).parent / d["storico"])
        if str(d.get("anno_base")) not in st["anni"]:
            sys.exit(f"anno_base {d.get('anno_base')} non presente in {d['storico']}")
        err = controlla(st["anni"])
        if err:
            sys.exit("Storico non quadrato, correggerlo prima:\n  " + "\n  ".join(err))
        d["base"] = {k: v for k, v in st["anni"][str(d["anno_base"])].items() if k in VOCI}
    err = valida(d)
    if not err and d.get("base"):
        b = d["base"]
        deb = sum(b.get(k, 0) for k in DEB_FIN if k != "soci_fin")
        resid = sum(f["residuo"] for f in d["ipotesi"].get("finanziamenti", []) if "residuo" in f)
        if resid > deb + 3:
            err.append(f"finanziamenti: residui dichiarati {it(resid)} superiori ai debiti finanziari in bilancio {it(deb)}")
    if err:
        voci = {}
        for x in err:
            k, _, m = x.partition(": ")
            voci.setdefault(k.removesuffix(".v"), []).append(m)
        print(f"PIANO INCOMPLETO, {len(voci)} voci. Dati da chiedere al cliente oppure da stimare con fonte dichiarata.\n"
              f"tipo = uno tra {', '.join(TIPI)}; fonte = documento e pagina, statistica con link, oppure motivazione dell'ipotesi.\n  - "
              + "\n  - ".join(f"{k}: {'; '.join(m)}" for k, m in voci.items()))
        sys.exit(2)
    out = Path(cartella)
    out.mkdir(parents=True, exist_ok=True)
    W, V, F, et = calcola(d, out / "business-plan.xlsx")
    v = {k: [c.v for c in x] for k, x in V.items()}
    n = len(et)
    if max(abs(x) for x in v["sbilancio"]) > 1:
        sys.exit(f"ERRORE DEL MODELLO: lo stato patrimoniale non quadra {v['sbilancio']}. Non usare questi numeri.")

    scen = {"Base": v, **{k: valori(d, i + 2) for i, k in enumerate(d["scenari"])}}
    al = allarmi(d, v, et)
    PROVE = (("ricavi", "Calo dei ricavi in tutti gli anni", "pct", -0.6), ("dso", "Giorni di incasso in più", "gg", 180), ("tassi", "Aumento dei tassi variabili", "pct", 0.10))
    lim = {k: {"cassa": limite(d, k, mx, cassa_ok), "dscr": limite(d, k, mx, dscr_ok)} for k, _, _, mx in PROVE}
    sens = sensibilita(d)
    el = elenco_ipotesi(d)

    s = W["Scenari"]
    s.titolo("Scenari a confronto e prova di resistenza", "Valori fissati al momento del calcolo. Per rivederli dal vivo cambiare lo scenario nel foglio Ipotesi.")
    KS = [("ricavi", "Ricavi"), ("ebitda", "EBITDA"), ("utile", "Utile"), ("fco", "Flusso operativo"), ("cassa", "Liquidità finale"), ("dscr", "DSCR"), ("pfn_ebitda", "PFN / EBITDA")]
    righe_sc = []
    for nome, x in scen.items():
        s.testata(nome.upper(), et)
        for k, voce in KS:
            celle = [None if (t == 0 and k in ("fco", "dscr")) else C(x[k][t]) for t in range(n)]
            s.riga(voce, n, lambda t, r: celle[t], F[k])
            righe_sc.append((f"{nome}: {voce}", [x[k][t] for t in range(1, n)], F[k]))
        s.salta()
    dal2 = " (dal 2° anno)" if avvio(v) else ""
    fisso = valori(d, extra={"tassi": 0.1})["cassa"] == v["cassa"]
    gia = (f"già nel caso base: mancano {it(-min(v['cassa'][1:]))} €", f"già nel caso base: minimo {it(min((x for x in v['dscr'][2 if avvio(v) else 1:] if x is not None), default=None), 'x')}")
    fresco = " , ".join(f"ABS({V[k][t].f}-({v[k][t]!r}))<1" for k in ("ricavi", "ebitda", "cassa") for t in range(1, n)).replace(" , ", ",")
    s.riga("Questi valori sono aggiornati?", 1, lambda t, r: C("sì", f'IF({W.sel.f}<>1,"scegliere lo scenario 1",IF(AND({fresco}),"sì","NO, ricalcolare"))'), nota="confronto con il modello vivo")
    s.salta()
    s.testata("QUANTO PUÒ PEGGIORARE UNA SOLA VARIABILE", ["DSCR sotto 1" + dal2], "cassa sotto zero")
    testo_lim = []
    for k, voce, f, mx in PROVE:
        a, b = (g if x is None else "nessun effetto: tassi fissi" if k == "tassi" and fisso else ("oltre " if x == mx else "") + it(x, f)
                for x, g in zip((lim[k]["cassa"], lim[k]["dscr"]), gia))
        s.testo(voce, a, b); testo_lim.append(f"| {voce} | {a} | {b} |")

    s = W["Controlli"]
    s.titolo("Controlli e punti da verificare", "Calcolati dal motore, da leggere prima di consegnare il piano")
    s.testata("CONTROLLI VIVI (si aggiornano con lo scenario)", et[1:])
    for voce, prova in (("Attivo = passivo", lambda t: (abs(V["sbilancio"][t].v) < 1, f"ABS({V['sbilancio'][t].f})<1")),
                        ("Liquidità non negativa", lambda t: (V["cassa"][t].v >= 0, f"{V['cassa'][t].f}>=0")),
                        ("DSCR almeno 1", lambda t: (V["dscr"][t].v is None or V["dscr"][t].v >= 1, f"IF(ISNUMBER({V['dscr'][t].f}),{V['dscr'][t].f}>=1,TRUE)")),
                        ("Patrimonio netto positivo", lambda t: (V["pn"][t].v > 0, f"{V['pn'][t].f}>0"))):
        s.riga(voce, n - 1, lambda t, r: (lambda x: C("OK" if x[0] else "NO", f'IF({x[1]},"OK","NO")'))(prova(t + 1)))
    s.salta()
    s.testo("Allarmi al momento del calcolo", "Descrizione", bold=True)
    for a, x in al:
        s.testo(a, x, **({"font_color": "#C0392B", "bold": True} if a == "BLOCCANTE" else {}))
    s.salta()
    s.testo("IPOTESI DA VALIDARE PER PRIME (peggioramento del 10%)", "Effetto sulla liquidità finale, €", bold=True)
    for nome, dc, _ in sens[:12]:
        s.testo(nome, round(dc), num_format="#,##0;[Red]-#,##0")

    s = W["Sintesi"]
    s.titolo(f"Business plan {a_nome(d)}", f"{et[1][:-1]}-{et[-1][:-1]} · {d.get('finalita', '')} · bozza di lavoro da validare")
    s.testata("€", et)
    for k, voce in KS[:1] + [("ebitda", "EBITDA"), ("ebitda_margin", "EBITDA margin"), ("utile", "Utile (perdita)"), ("fco", "Flusso operativo"), ("cassa", "Liquidità finale"), ("pfn", "PFN (positiva = debito)"), ("pn", "Patrimonio netto"), ("dscr", "DSCR")]:
        s.riga(voce, n, lambda t, r, k=k: None if t == 0 and k in ("fco", "dscr") else C(V[k][t].v, V[k][t].f), F[k])
    if s.ws:
        for i, (nome, righe, tipo) in enumerate((("Ricavi ed EBITDA", (3, 4), "column"), ("Liquidità finale", (8,), "column"))):
            ch = W.wb.add_chart({"type": tipo})
            for j, r in enumerate(righe):
                ch.add_series({"name": ["Sintesi", r + 1, 0], "categories": ["Sintesi", 3, 2, 3, 1 + n], "values": ["Sintesi", r + 1, 2, r + 1, 1 + n], "fill": {"color": (NAVY, TEAL)[(i + j) % 2]}, "gap": 80})
            ch.set_title({"name": nome, "name_font": {"size": 11, "color": NAVY}, "overlay": False})
            ch.set_legend({"position": "bottom"} if len(righe) > 1 else {"none": True})
            ch.set_y_axis({"major_gridlines": {"visible": True, "line": {"color": "#E3E7EF"}}, "num_format": "#,##0"})
            ch.set_size({"width": 560, "height": 270})
            s.ws.insert_chart(s.r + 1, 0 if i == 0 else 3, ch, {"x_offset": 5 if i == 0 else 60})
    if confronta:
        altro = leggi_json(confronta)["valori"]
        s = W.fogli["Confronto"] = Foglio(W, "Confronto")
        s.titolo("Questo piano e l'alternativa", "I valori dell'alternativa sono fissi; quelli di questo piano si ricalcolano.")
        for k, voce in KS:
            s.testata(voce.upper(), et[1:])
            s.riga("Questo piano", n - 1, lambda t, r: C(V[k][t + 1].v, V[k][t + 1].f), F[k])
            s.riga("Alternativa", n - 1, lambda t, r: C(altro[k].get(et[t + 1].rstrip("P"))), F[k])
            s.salta()
    W["Sintesi"].ws.activate()
    W.chiudi()

    def tab(titolo, kk):
        return tabella_md([titolo] + et, [(voce, [None if x is None else x for x in v[k]], F[k]) for k, voce in kk])
    T = {
        "sintesi": tab("€", [("ricavi", "Ricavi"), ("ebitda", "EBITDA"), ("ebitda_margin", "EBITDA margin"), ("utile", "Utile (perdita)"), ("cassa", "Liquidità finale"), ("pfn", "PFN (positiva = debito)"), ("pn", "Patrimonio netto"), ("dscr", "DSCR")]),
        "conto_economico": tab("€", [("ricavi", "Ricavi"), ("altri", "Altri ricavi e contributi"), ("materie", "Consumo di materie"), ("servizi", "Servizi"), ("godimento", "Godimento beni di terzi"), ("oneri", "Oneri diversi"), ("va", "**Valore aggiunto**"), ("personale", "Personale"), ("ebitda", "**EBITDA**"), ("amm", "Ammortamenti"), ("ebit", "**EBIT**"), ("oneri_fin", "Oneri finanziari netti"), ("ebt", "Risultato ante imposte"), ("imposte", "Imposte"), ("utile", "**Utile (perdita)**")]),
        "stato_patrimoniale": tab("€", [("immob", "Immobilizzazioni"), ("immob_fin", "Immobilizzazioni finanziarie"), ("sp_rim", "Rimanenze"), ("sp_cred", "Crediti verso clienti"), ("sp_altri", "Altri crediti e ratei"), ("sp_cimp", "Crediti per imposte"), ("sp_iva", "Credito IVA su investimenti"), ("liquidita", "Liquidità"), ("attivo", "**Totale attivo**"), ("sp_pn", "Patrimonio netto"), ("sp_fondi", "Fondi rischi"), ("sp_tfr", "TFR"), ("sp_mloltre", "Finanziamenti oltre 12 mesi"), ("sp_mlentro", "Finanziamenti entro 12 mesi"), ("sp_fidi", "Fidi a breve"), ("sp_soci", "Finanziamenti soci"), ("scoperto", "Fabbisogno non coperto"), ("sp_forn", "Fornitori"), ("sp_altrid", "Altri debiti e ratei"), ("sp_dimp", "Debiti per imposte"), ("sp_risc", "Risconti su contributi"), ("passivo", "**Totale passivo**")]),
        "rendiconto": tabella_md(["€"] + et[1:], [(voce, v[k][1:], "eur") for k, voce in [("rf_utile", "Utile (perdita)"), ("rf_amm", "Ammortamenti"), ("rf_tfr", "Variazione TFR"), ("rf_contr", "Contributi non monetari"), ("rf_ccn", "Variazione circolante"), ("rf_imp", "Variazione debiti imposte"), ("fco", "**A. Gestione operativa**"), ("rf_capex", "Investimenti"), ("rf_cinc", "Contributi incassati"), ("rf_iva", "IVA su investimenti"), ("fci", "**B. Investimento**"), ("rf_erog", "Nuovi finanziamenti"), ("rf_quote", "Rimborsi"), ("rf_fidi", "Fidi"), ("rf_soci", "Soci"), ("rf_aum", "Aumenti di capitale"), ("rf_div", "Dividendi"), ("fcf", "**C. Finanziamento**"), ("variazione", "Variazione liquidità"), ("cassa", "**Liquidità finale**")]]),
        "indici": tabella_md(["Indice"] + et[1:], [(voce, v[k][1:], F[k]) for k, voce in [("crescita", "Crescita ricavi"), ("ebitda_margin", "EBITDA margin"), ("ros", "ROS"), ("roe", "ROE"), ("equity_ratio", "PN / attivo"), ("pfn_ebitda", "PFN / EBITDA"), ("pfn_pn", "PFN / PN"), ("icr", "EBITDA / oneri finanziari"), ("dscr", "DSCR"), ("dscr_mant", "DSCR dopo investimenti di mantenimento"), ("dscr_eba", "EBITDA / servizio del debito"), ("current", "Current ratio"), ("bep", "Ricavi di pareggio (€)"), ("margine_sicurezza", "Margine di sicurezza")]]),
        "debito": tabella_md(["€"] + et, [(f"{x['nome']}: {voce}", v[f"mutuo{i}_{k}"], "eur") for i, x in enumerate(d["ipotesi"].get("finanziamenti", []), 1)
                                         for k, voce in (("erogato", "erogazione"), ("quota", "quota capitale"), ("interessi", "interessi"), ("residuo", "**debito residuo**"))]),
        "scenari": tabella_md(["Scenario"] + et[1:], righe_sc),
        "resistenza": "| Variabile (una alla volta) | Cassa sotto zero da | DSCR sotto 1 da" + dal2 + " |\n|---|---:|---:|\n" + "\n".join(testo_lim),
        "ipotesi": "| Ipotesi | Valore | Natura | Fonte o motivazione |\n|---|---|---|---|\n" + "\n".join(f"| {a} | {b_} | {x['tipo']} | {x['fonte'].replace('|', '/')} |" for a, b_, x in el),
        "sensibilita": "| Se peggiora del 10% | Liquidità finale, € | EBITDA ultimo anno, € |\n|---|---:|---:|\n" + "\n".join(f"| {a} | {it(x)} | {it(y)} |" for a, x, y in sens[:10]),
        "controlli": "\n".join(f"- **{a}**: {x}" for a, x in al) or "- Nessun allarme.",
    }
    grafici(v, et, out)
    scrivi_json(out / "risultati.json", {"valori": {k: {e.rstrip("P"): x[i] for i, e in enumerate(et)} for k, x in v.items()}, "formati": F, "voci": W.voci, "tabelle": T,
                                         "allarmi": al, "limiti": lim, "scenari": {k: {kk: x[kk] for kk, _ in KS} for k, x in scen.items()}})
    print(f"Modello quadrato in tutti gli anni. Scritti {out / 'business-plan.xlsx'}, risultati.json\n\n{T['sintesi']}\n\n{T['resistenza']}\n\n{T['sensibilita']}\n\n"
          f"Segnaposto per la relazione. {{{{tabella:X}}}}: {', '.join(T)}\n{{{{v:X:anno}}}} e {{{{confronto:X}}}}: "
          + ", ".join(k for k in F if not k.startswith(("ip_", "sp_", "rf_"))) + "\n")
    for a, x in al:
        print(f"[{a}] {x}")


def a_nome(d): return d.get("azienda", {}).get("denominazione", "") or "senza nome"


def modello(startup):
    q = lambda v: {"v": v, "tipo": "", "fonte": ""}
    unita = {"eur": "€", "pct": "decimale, 0.05 = 5%", "pct2": "decimale, 0.05 = 5%", "gg": "giorni, su importi netto IVA"}
    ip = {k: {"voce": f"{SEMPLICI[k][0]} ({unita[SEMPLICI[k][1]]})", **q(None)} for k in SEMPLICI if SEMPLICI[k][2]}
    ip["ricavi"] = [{"nome": "Linea A", "prezzo": [None] * 5, "capacita": [None] * 5, "saturazione": [None] * 5, "costo_var_pct": 0, "tipo": "", "fonte": ""}] if startup else \
        [{"nome": "Linea A", "base": None, "crescita": [None] * 5, "tipo": "", "fonte": ""}]
    ip["personale"] = [{"ruolo": "Operai", "fte": [None] * 5, "costo": None, "crescita": 0.02, "dipendente": True, "tipo": "", "fonte": ""}]
    ip["investimenti"] = [{"nome": "", "v": [None] * 5, "vita": None, "iva": None, "iva_indetraibile": 0, "mantenimento": False, "tipo": "", "fonte": ""}]
    ip["contributi"] = []
    ip["finanziamenti"] = [] if startup else [{"nome": "Mutuo esistente", "residuo": None, "quote": [None] * 5, "tasso": None, "tipo": "", "fonte": ""}]
    ip["finanziamenti"].append({"nome": "Nuovo mutuo", "importo": None, "anno": 1, "mese": None, "durata": None, "preammortamento_mesi": 0, "metodo": "francese", "tasso": None, "tipo": "", "fonte": ""})
    ip["perdite_pregresse"] = q(None)
    d = {"_istruzioni": "tipo = dato | calcolato | stimato | ipotesi. fonte = documento e pagina, statistica con link, o motivazione. Percentuali in decimali (0.05). 'v' = numero unico o un valore per anno. Le ipotesi in euro accettano anche {base, crescita}. Ricavi: prezzo × capacita × saturazione, dove capacita è la quantità massima producibile dalla risorsa più scarsa, meglio se per fattori: {\"fisioterapisti\": 2, \"sedute al giorno\": 8, \"giorni\": [172, 230, 230, 230, 230]}; oppure prezzo × volume, oppure {base, crescita}. costo_var_pct = costo che segue solo quella linea (collaboratori a percentuale, provvigioni): non metterlo in servizi_var_pct, che vale su tutti i ricavi. Voci che non esistono: v 0 con fonte 'non presente'. 'anno' dei finanziamenti e contributi: 1 = primo anno di piano. base_natura: preconsuntivo se l'anno base non ha ancora un bilancio. Investimenti: v senza IVA, iva = aliquota DETRAIBILE (0.22); se l'attività è esente (sanità, formazione, assicurazioni) l'IVA è un costo: iva 0 e iva_indetraibile 0.22, anche affitti e servizi vanno messi IVA compresa; vita 0 se non si ammortizza (cauzioni, terreni); mantenimento true per le sostituzioni ordinarie. Mutui nuovi a rate mensili: mese = mese di erogazione, durata = anni di rimborso dopo i preammortamento_mesi; tasso_fisso true se il tasso è fisso. Personale: dipendente false per amministratori e collaboratori (niente TFR, indeducibili IRAP). Scenari, chiavi ammesse: " + "; ".join(f"{k} = {v[0]}" for k, v in SHOCK.items()) + ".",
         "azienda": {"denominazione": "", "ateco": "", "forma": ""}, "finalita": "", "anno_base": "2025", "base_natura": "consuntivo", "orizzonte": 5,
         "storico": "storico.json", "ipotesi": ip,
         "scenari": {"Avverso": {"ricavi": -0.10, "materie": 0.01, "dso": 15, "tassi": 0.01}, "Severo": {"ricavi": -0.20, "materie": 0.02, "costi_fissi": 0.05, "dso": 30, "tassi": 0.02}}}
    if startup:
        d.pop("storico"); ip.pop("iva_recupero")
        ip["iva_correnti"] = {"voce": "aliquote IVA medie, 0.10 = 10%; 0 dove non c'è IVA", **dict.fromkeys(IVA), "tipo": "", "fonte": ""}
        d = {"avvio": "AAAA-MM, mese di apertura al pubblico: dopo lavori, autorizzazioni e delibera del mutuo. I giorni, gli addetti e i canoni del primo anno vanno ridotti ai mesi effettivi", **d}
    return d


def compatto(d):
    """Una voce per riga: il modulo si legge e si compila senza aprire il codice."""
    j = lambda x: json.dumps(x, ensure_ascii=False)
    righe = [f' {j(k)}: ' + ("{\n" + ",\n".join(f"  {j(a)}: {j(b)}" for a, b in v.items()) + "\n }" if k in ("ipotesi", "scenari") else j(v)) for k, v in d.items()]
    return "{\n" + ",\n".join(righe) + "\n}\n"


def main():
    console_utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    m = s.add_parser("modello"); m.add_argument("--startup", action="store_true"); m.add_argument("-o", required=True)
    c = s.add_parser("calcola"); c.add_argument("piano"); c.add_argument("-o", required=True)
    c.add_argument("--confronta", help="risultati.json di un altro piano: aggiunge il foglio Confronto")
    x = p.parse_args()
    if x.cmd == "modello":
        Path(x.o).write_text(compatto(modello(x.startup)), encoding="utf-8"); print("Scritto", x.o)
    else:
        esegui(x.piano, x.o, x.confronta)


if __name__ == "__main__":
    main()
