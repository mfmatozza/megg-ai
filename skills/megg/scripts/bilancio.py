"""Bilancio: estrazione da XBRL, controlli di quadratura, riclassificazione, indici, segnali.

  python bilancio.py estrai bilancio.xbrl [altro.xbrl ...] -o storico.json
  python bilancio.py modello -o storico.json          (schema vuoto da compilare leggendo un PDF)
  python bilancio.py analizza storico.json -o cartella/ [--mcc industria|commercio|servizi]
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from foglio import Cartella, C, console_utf8, div, leggi_json, scrivi_json, tabella_md

# voce: (etichetta, regex sul nome del concetto itcc-ci, True se e' di stato patrimoniale)
VOCI = {
    "ricavi": ("Ricavi vendite e prestazioni (A1)", r"ValoreProduzioneRicaviVenditePrestazioni", 0),
    "var_rim_prodotti": ("Variazione rimanenze prodotti e lavori (A2+A3)", r"ValoreProduzioneVariazioni\w+", 0),
    "incrementi_immob": ("Incrementi immobilizzazioni (A4)", r"ValoreProduzioneIncrementi\w+", 0),
    "altri_ricavi": ("Altri ricavi (A5)", r"ValoreProduzioneAltriRicaviProventiTotale\w+", 0),
    "materie": ("Materie prime e merci (B6)", r"CostiProduzioneMateriePrime\w+", 0),
    "servizi": ("Servizi (B7)", r"CostiProduzioneServizi", 0),
    "godimento": ("Godimento beni di terzi (B8)", r"CostiProduzioneGodimentoBeniTerzi", 0),
    "personale": ("Personale (B9)", r"CostiProduzionePersonaleTotale\w+", 0),
    "ammortamenti": ("Ammortamenti e svalutazioni (B10)", r"CostiProduzioneAmmortamentiSvalutazioniTotale\w+", 0),
    "var_rim_materie": ("Variazione rimanenze materie (B11)", r"CostiProduzioneVariazioni\w+", 0),
    "accantonamenti": ("Accantonamenti (B12+B13)", r"CostiProduzione(AccantonamentiRischi|AltriAccantonamenti)", 0),
    "oneri_diversi": ("Oneri diversi di gestione (B14)", r"CostiProduzioneOneriDiversiGestione", 0),
    "proventi_fin": ("Proventi finanziari (C15+C16)", r"ProventiOneriFinanziari(ProventiPartecipazioniTotale\w+|AltriProventiFinanziariTotaleAltriProventiFinanziari)", 0),
    "oneri_fin": ("Oneri finanziari (C17)", r"ProventiOneriFinanziariInteressiAltriOneriFinanziariTotale\w+", 0),
    "utili_cambi": ("Utili e perdite su cambi (C17-bis)", r"ProventiOneriFinanziariUtiliPerditeCambi", 0),
    "rettifiche_fin": ("Rettifiche attività finanziarie (D)", r"(RettificheValore\w*)?TotaleRettifiche\w+", 0),
    "imposte": ("Imposte (20)", r"ImposteRedditoEsercizio\w*Totale\w+", 0),
    "utile": ("Utile (perdita) dell'esercizio", r"UtilePerditaEsercizio", 0),
    "crediti_soci": ("Crediti verso soci (A)", r"TotaleCreditiVersoSoci\w*", 1),
    "immob_immateriali": ("Immobilizzazioni immateriali", r"TotaleImmobilizzazioniImmateriali", 1),
    "immob_materiali": ("Immobilizzazioni materiali", r"TotaleImmobilizzazioniMateriali", 1),
    "immob_finanziarie": ("Immobilizzazioni finanziarie", r"TotaleImmobilizzazioniFinanziarie", 1),
    "rimanenze": ("Rimanenze", r"TotaleRimanenze", 1),
    "crediti_clienti": ("Crediti verso clienti", r"(Crediti)*VersoClientiTotale\w+", 1),
    "crediti_altri": ("Altri crediti (tributari, imposte anticipate, altri)", None, 1),
    "attivita_fin": ("Attività finanziarie non immobilizzate", r"TotaleAttivitaFinanziarie(Che)?Non\w+", 1),
    "liquidita": ("Disponibilità liquide", r"TotaleDisponibilitaLiquide", 1),
    "ratei_attivi": ("Ratei e risconti attivi", r"AttivoRateiRisconti|TotaleAttivoRateiRisconti", 1),
    "capitale": ("Capitale sociale", r"PatrimonioNettoCapitale", 1),
    "riserve": ("Riserve e utili/perdite a nuovo", None, 1),
    "utile_sp": ("Utile (perdita) nel patrimonio netto", r"PatrimonioNettoUtilePerditaEsercizio", 1),
    "fondi_rischi": ("Fondi rischi e oneri", r"TotaleFondiRischiOneri", 1),
    "tfr": ("TFR", r"TrattamentoFineRapportoLavoroSubordinato", 1),
    "banche_breve": ("Debiti verso banche entro 12 mesi", r"(Debiti)*VersoBancheEsigibiliEntro\w+", 1),
    "banche_ml": ("Debiti verso banche oltre 12 mesi", r"(Debiti)*VersoBancheEsigibiliOltre\w+", 1),
    "soci_fin": ("Debiti verso soci per finanziamenti", r"(Debiti)*VersoSociFinanziamentiTotale\w+", 1),
    "altri_fin": ("Obbligazioni e altri finanziatori", r"(Debiti)*(VersoAltriFinanziatori|Obbligazioni|ObbligazioniConvertibili)Totale\w+", 1),
    "fornitori": ("Debiti verso fornitori", r"(Debiti)*VersoFornitoriTotale\w+", 1),
    "debiti_trib_prev": ("Debiti tributari e previdenziali", r"(Debiti)*(Tributari|VersoIstituti\w*?)Totale\w+", 1),
    "debiti_altri": ("Acconti e altri debiti", None, 1),
    "ratei_passivi": ("Ratei e risconti passivi", r"PassivoRateiRisconti|TotalePassivoRateiRisconti", 1),
}
CONTROLLO = {
    "totale_immob": r"TotaleImmobilizzazioni", "totale_crediti": r"TotaleCrediti", "totale_attivo": r"TotaleAttivo",
    "patrimonio_netto": r"TotalePatrimonioNetto", "totale_debiti": r"TotaleDebiti",
    "debiti_entro": r"DebitiEsigibiliEntroEsercizioSuccessivo", "debiti_oltre": r"DebitiEsigibiliOltreEsercizioSuccessivo",
    "crediti_oltre": r"CreditiEsigibiliOltreEsercizioSuccessivo", "totale_passivo": r"TotalePassivo",
    "valore_produzione": r"TotaleValoreProduzione", "costi_produzione": r"TotaleCostiProduzione",
    "utile_ante_imposte": r"RisultatoPrimaImposte",
}
CE = [k for k, v in VOCI.items() if not v[2]]
ATT = ["crediti_soci", "immob_immateriali", "immob_materiali", "immob_finanziarie", "rimanenze",
       "crediti_clienti", "crediti_altri", "attivita_fin", "liquidita", "ratei_attivi"]
PN = ["capitale", "riserve", "utile_sp"]
DEB_FIN = ["banche_breve", "banche_ml", "soci_fin", "altri_fin"]
DEB = DEB_FIN + ["fornitori", "debiti_trib_prev", "debiti_altri"]
PASS = PN + ["fondi_rischi", "tfr"] + DEB + ["ratei_passivi"]


def estrai(files):
    anni, meta, avvisi = {}, {}, []
    for f in files:
        dati = Path(f).read_bytes()
        if b"<!DOCTYPE" in dati or b"<!ENTITY" in dati:
            sys.exit(f"{f}: XML con DTD/entità, rifiutato per sicurezza")
        try:
            root = ET.fromstring(dati)
        except ET.ParseError as e:
            sys.exit(f"{f}: non è un XBRL leggibile ({e}). Se è un PDF, leggilo e compila lo schema di `modello`.")
        ctx = {}
        for c in root.iter():
            if c.tag.endswith("}context"):
                istante = [x.text.strip() for x in c.iter() if x.tag.endswith(("}instant", "}endDate"))]
                dimensioni = any(x.tag.endswith(("}explicitMember", "}typedMember")) for x in c.iter())
                if istante and not dimensioni:
                    ctx[c.get("id")] = istante[0][:4]
        for e in root:
            if "/itcc/" not in e.tag or e.text is None:
                continue
            nome, anno = e.tag.split("}")[1], ctx.get(e.get("contextRef"))
            if e.get("unitRef") is None:
                if nome in ("DatiAnagraficiDenominazione", "DatiAnagraficiFormaGiuridica", "DatiAnagraficiSettoreAttivitaPrevalenteAteco"):
                    meta[nome.replace("DatiAnagrafici", "").lower()] = e.text.strip()
                continue
            if anno is None or not e.text.strip():
                continue
            d = anni.setdefault(anno, {})
            noto = False
            for k, rx in [(k, v[1]) for k, v in VOCI.items()] + list(CONTROLLO.items()):
                if rx and re.fullmatch(rx, nome):
                    d.setdefault(k, {})[nome] = float(e.text)
                    noto = True
            if not noto and float(e.text) and not nome.startswith("CreditiEsigibili") and re.match(r"(Debiti|Crediti)|Verso(Banche|Fornitori|Clienti|Soci)", nome):
                avvisi.append(f"{anno}: voce non assegnata {nome} = {float(e.text):,.0f}: finita nelle voci residuali, controllare.")
    if not anni:
        sys.exit("Nessun dato itcc-ci trovato: il file non è un bilancio XBRL italiano.")
    out = {}
    for anno, d in sorted(anni.items()):
        y = {k: sum(v.values()) for k, v in d.items()}
        g = lambda k: y.get(k, 0)
        # voci residuali: calcolate per differenza dai totali ufficiali
        if "patrimonio_netto" in y:
            y["riserve"] = g("patrimonio_netto") - g("capitale") - g("utile_sp")
        if "totale_crediti" in y:
            y["crediti_altri"] = g("totale_crediti") - g("crediti_clienti")
            if not g("crediti_clienti"):
                avvisi.append(f"{anno}: crediti senza dettaglio (bilancio abbreviato/micro): 'crediti_clienti' = 0, da ripartire con la nota integrativa o la contabilità.")
        if "totale_debiti" in y:
            y["debiti_altri"] = g("totale_debiti") - sum(g(k) for k in DEB if k != "debiti_altri")
            if not (g("fornitori") or g("banche_breve") or g("banche_ml")):
                avvisi.append(f"{anno}: debiti senza dettaglio: tutto in 'debiti_altri'. PFN, DSO/DPO e DSCR NON sono attendibili finché non si ripartiscono.")
        if "totale_immob" in y:
            diff = g("totale_immob") - g("immob_immateriali") - g("immob_materiali") - g("immob_finanziarie")
            if abs(diff) > 2:
                avvisi.append(f"{anno}: immobilizzazioni non dettagliate per {diff:,.0f}: attribuite alle materiali.")
                y["immob_materiali"] = g("immob_materiali") + diff
        out[anno] = {k: round(y.get(k, 0), 2) for k in list(VOCI) + list(CONTROLLO) if k in VOCI or k in y}
    return {"azienda": meta, "origine": [Path(f).name for f in files], "anni": out, "avvisi": avvisi}


def modello():
    vuoto = {k: 0 for k in VOCI}
    vuoto.update({k: None for k in CONTROLLO})
    return {"azienda": {"denominazione": "", "formagiuridica": "", "ateco": ""}, "origine": [],
            "_istruzioni": "Importi in euro, costi e oneri POSITIVI, perdite negative. I campi di controllo (totali) si copiano dal bilancio: servono a verificare la lettura. Non lasciare 0 una voce non leggibile: segnalarla in 'avvisi'.",
            "_etichette": {k: v[0] for k, v in VOCI.items()},
            "anni": {"2024": dict(vuoto), "2025": dict(vuoto)}, "avvisi": []}


def controlla(anni, tol=3):
    """Quadrature. Restituisce la lista di errori: vuota = bilancio letto correttamente."""
    err = []
    for a, y in anni.items():
        g = lambda k: y.get(k) or 0
        ricav = g("ricavi") + g("var_rim_prodotti") + g("incrementi_immob") + g("altri_ricavi")
        costi = sum(g(k) for k in ("materie", "servizi", "godimento", "personale", "ammortamenti", "var_rim_materie", "accantonamenti", "oneri_diversi"))
        ante = ricav - costi + g("proventi_fin") - g("oneri_fin") + g("utili_cambi") + g("rettifiche_fin")
        prove = [("Attivo = Passivo", sum(g(k) for k in ATT), sum(g(k) for k in PASS)),
                 ("CE: risultato ricalcolato = utile", ante - g("imposte"), g("utile")),
                 ("Utile CE = utile SP", g("utile"), g("utile_sp"))]
        for k, v in (("totale_attivo", sum(g(x) for x in ATT)), ("totale_passivo", sum(g(x) for x in PASS)),
                     ("patrimonio_netto", sum(g(x) for x in PN)), ("totale_debiti", sum(g(x) for x in DEB)),
                     ("valore_produzione", ricav), ("costi_produzione", costi), ("utile_ante_imposte", ante)):
            if y.get(k) is not None:
                prove.append((f"{k} dichiarato = somma voci", y[k], v))
        if y.get("debiti_entro") is not None and y.get("totale_debiti") is not None:
            prove.append(("debiti entro + oltre = totale", g("debiti_entro") + g("debiti_oltre"), y["totale_debiti"]))
        err += [f"{a}: {n}: {x:,.0f} contro {z:,.0f} (differenza {x - z:,.0f})" for n, x, z in prove if abs(x - z) > tol]
    return err


def indici(cart, anni):
    """Costruisce i fogli Bilancio, Riclassificato, Indici. Restituisce {nome: ([celle], formato)}."""
    ks = list(anni)
    n = len(ks)
    s = cart["Bilancio"]
    s.titolo("Bilancio riportato", "Celle gialle = dati copiati dal bilancio. Tutto il resto del file si ricalcola da qui.")
    B = {}
    for tit, gruppo in (("CONTO ECONOMICO", CE), ("ATTIVO", ATT), ("PASSIVO", PASS)):
        s.testata(tit, ks)
        for k in gruppo:
            B[k] = s.riga(VOCI[k][0], n, lambda t, r, k=k: anni[ks[t]].get(k) or 0, inp=True)
        s.salta()
    S = lambda t, *kk: sum((B[k][t] for k in kk), 0)
    ND = C(None, '"n.d."')
    # bilancio abbreviato/micro: senza dettaglio dei debiti la PFN sarebbe un numero falso
    cieco = [bool(y.get("debiti_altri")) and not any(y.get(k) for k in DEB if k != "debiti_altri") for y in anni.values()]

    s = cart["Riclassificato"]
    s.titolo("Conto economico e stato patrimoniale riclassificati", "CE a valore aggiunto; SP finanziario e gestionale")
    R = {}

    def riga(k, voce, fn, formato="eur", forte=False, nota=""):
        R[k] = s.riga(voce, n, fn, formato, nota, forte)
    s.testata("CONTO ECONOMICO", ks)
    riga("vdp", "Valore della produzione", lambda t, r: S(t, "ricavi", "var_rim_prodotti", "incrementi_immob", "altri_ricavi"), forte=True)
    riga("esterni", "Costi esterni (B6+B7+B8+B11+B14)", lambda t, r: S(t, "materie", "servizi", "godimento", "var_rim_materie", "oneri_diversi"))
    riga("va", "Valore aggiunto", lambda t, r: R["vdp"][t] - R["esterni"][t], forte=True)
    riga("pers", "Costo del personale", lambda t, r: B["personale"][t] * 1)
    riga("ebitda", "EBITDA (MOL)", lambda t, r: R["va"][t] - R["pers"][t], forte=True, nota="prima di ammortamenti, svalutazioni, accantonamenti")
    riga("amm", "Ammortamenti, svalutazioni, accantonamenti", lambda t, r: S(t, "ammortamenti", "accantonamenti"))
    riga("ebit", "EBIT (A-B)", lambda t, r: R["ebitda"][t] - R["amm"][t], forte=True)
    riga("gestfin", "Gestione finanziaria e rettifiche", lambda t, r: S(t, "proventi_fin", "utili_cambi", "rettifiche_fin") - B["oneri_fin"][t])
    riga("ebt", "Risultato ante imposte", lambda t, r: R["ebit"][t] + R["gestfin"][t])
    riga("utile", "Utile (perdita)", lambda t, r: R["ebt"][t] - B["imposte"][t], forte=True)
    s.salta()
    s.testata("STATO PATRIMONIALE", ks)
    riga("fisso", "Attivo immobilizzato", lambda t, r: S(t, "immob_immateriali", "immob_materiali", "immob_finanziarie"))
    riga("corrente", "Attivo corrente", lambda t, r: S(t, "crediti_soci", "rimanenze", "crediti_clienti", "crediti_altri", "attivita_fin", "liquidita", "ratei_attivi"), nota="crediti oltre 12 mesi inclusi: verificare")
    riga("attivo", "Totale attivo", lambda t, r: R["fisso"][t] + R["corrente"][t], forte=True)
    riga("pn", "Patrimonio netto", lambda t, r: S(t, *PN), forte=True)
    riga("oltre", "Passività consolidate", lambda t, r: S(t, "fondi_rischi", "tfr") + (anni[ks[t]].get("debiti_oltre") or anni[ks[t]].get("banche_ml") or 0), nota="fondi, TFR, debiti oltre 12 mesi")
    riga("breve", "Passività correnti", lambda t, r: S(t, *PASS) - R["pn"][t] - R["oltre"][t])
    riga("deb_fin", "Debiti finanziari", lambda t, r: ND if cieco[t] else S(t, *DEB_FIN), nota="soci inclusi")
    riga("pfn", "Posizione finanziaria netta", lambda t, r: R["deb_fin"][t] - B["liquidita"][t] - B["attivita_fin"][t], forte=True, nota="positiva = indebitamento")
    riga("ccno", "Capitale circolante netto commerciale", lambda t, r: ND if cieco[t] else S(t, "rimanenze", "crediti_clienti") - B["fornitori"][t])

    s = cart["Indici"]
    s.titolo("Indici", "n.d. = denominatore nullo o negativo: l'indice non ha significato e non viene forzato")
    I = {}

    def ind(k, voce, fn, formato, nota):
        I[k] = (s.riga(voce, n, fn, formato, nota), formato, voce)
    acq = lambda t: S(t, "materie", "servizi", "godimento")
    s.testata("REDDITIVITÀ", ks, "formula")
    ind("crescita", "Crescita dei ricavi", lambda t, r: div(B["ricavi"][t] - B["ricavi"][t - 1], B["ricavi"][t - 1]) if t else ND, "pct", "ricavi t / t-1")
    ind("ebitda_margin", "EBITDA margin", lambda t, r: div(R["ebitda"][t], B["ricavi"][t]), "pct", "EBITDA / ricavi")
    ind("ros", "ROS", lambda t, r: div(R["ebit"][t], B["ricavi"][t]), "pct", "EBIT / ricavi")
    ind("roi", "ROI (ROA operativo)", lambda t, r: div(R["ebit"][t], R["attivo"][t]), "pct", "EBIT / totale attivo")
    ind("roe", "ROE", lambda t, r: div(R["utile"][t], R["pn"][t]), "pct", "utile / PN")
    ind("inc_pers", "Incidenza del personale", lambda t, r: div(B["personale"][t], B["ricavi"][t]), "pct", "B9 / ricavi")
    s.testata("LIQUIDITÀ", ks)
    ind("current", "Current ratio", lambda t, r: div(R["corrente"][t], R["breve"][t]), "x", "attivo corrente / passività correnti")
    ind("quick", "Quick ratio", lambda t, r: div(R["corrente"][t] - B["rimanenze"][t], R["breve"][t]), "x", "senza rimanenze")
    ind("cash", "Cash ratio", lambda t, r: div(B["liquidita"][t] + B["attivita_fin"][t], R["breve"][t]), "x", "liquidità / passività correnti")
    s.testata("STRUTTURA E DEBITO", ks)
    ind("equity_ratio", "Autonomia finanziaria", lambda t, r: div(R["pn"][t], R["attivo"][t]), "pct", "PN / attivo")
    ind("copertura", "Copertura delle immobilizzazioni", lambda t, r: div(R["pn"][t] + R["oltre"][t], R["fisso"][t]), "x", "(PN + consolidato) / fisso")
    ind("pfn_ebitda", "PFN / EBITDA", lambda t, r: div(R["pfn"][t], R["ebitda"][t]), "x", "")
    ind("pfn_pn", "PFN / PN", lambda t, r: div(R["pfn"][t], R["pn"][t]), "x", "")
    ind("icr", "Copertura oneri finanziari", lambda t, r: div(R["ebitda"][t], B["oneri_fin"][t]), "x", "EBITDA / oneri finanziari")
    s.testata("CICLO COMMERCIALE", ks)
    ind("dso", "Giorni incasso clienti (DSO)", lambda t, r: ND if B["crediti_altri"][t].v and not B["crediti_clienti"][t].v else div(B["crediti_clienti"][t] * 365, B["ricavi"][t]), "gg", "su ricavi al netto IVA")
    ind("dpo", "Giorni pagamento fornitori (DPO)", lambda t, r: ND if cieco[t] else div(B["fornitori"][t] * 365, acq(t)), "gg", "su B6+B7+B8 al netto IVA")
    ind("dio", "Giorni magazzino (DIO)", lambda t, r: div(B["rimanenze"][t] * 365, B["materie"][t] + B["var_rim_materie"][t]), "gg", "su consumo materie")
    return B, R, I


# Fondo di garanzia PMI, Disposizioni Operative (testo ottobre 2023), Parte IX A.1, societa' di capitali.
# (indice, limiti da Alto a Basso, True se piu' alto e' meglio, numeratore, denominatore)
_PC = lambda y: (y.get("debiti_entro") if y.get("debiti_entro") is not None else sum(y[k] for k in DEB) - y["banche_ml"]) + y["ratei_passivi"]
_EB = lambda y: (y["ricavi"] + y["var_rim_prodotti"] + y["incrementi_immob"] + y["altri_ricavi"] - y["materie"] - y["servizi"] - y["godimento"]
                 - y["var_rim_materie"] - y["oneri_diversi"] - y["personale"])
_AT, _PN = lambda y: sum(y[k] for k in ATT), lambda y: sum(y[k] for k in PN)
_DE, _OF, _FA = lambda y: sum(y[k] for k in DEB), lambda y: y["oneri_fin"], lambda y: y["ricavi"]
_LI = lambda y: y["liquidita"]
MCC = {
    "industria": [("Debiti a breve / fatturato", (.400, .425, .552, .751), 0, _PC, _FA), ("Patrimonio netto / attivo", (.418, .263, .159, .076), 1, _PN, _AT),
                  ("Oneri finanziari / debiti", (.010, .017, .025, .037), 0, _OF, _DE), ("Liquidità / fatturato", (.107, .040, .013, .010), 1, _LI, _FA),
                  ("Oneri finanziari / MOL", (.048, .138, .267, .486), 0, _OF, _EB), ("Fatturato / rimanenze", (11, 10.736, 5.929, 3.336), 1, _FA, lambda y: y["rimanenze"])],
    "commercio": [("Patrimonio netto / attivo", (.337, .197, .116, .057), 1, _PN, _AT), ("Fatturato / attivo", (1.700, 1.675, 1.286, .920), 1, _FA, _AT),
                  ("Oneri finanziari / debiti", (.007, .015, .025, .037), 0, _OF, _DE), ("Oneri finanziari / MOL", (.053, .153, .293, .503), 0, _OF, _EB),
                  ("Liquidità / fatturato", (.089, .037, .015, .010), 1, _LI, _FA)],
    "servizi": [("Debiti / patrimonio netto", (.998, 2.501, 5.415, 13.164), 0, _DE, _PN),
                ("Oneri finanziari / valore produzione", (.002, .006, .013, .028), 0, _OF, lambda y: y["ricavi"] + y["var_rim_prodotti"] + y["incrementi_immob"] + y["altri_ricavi"]),
                ("Liquidità / fatturato", (.130, .055, .022, .010), 1, _LI, _FA), ("Debiti a breve / fatturato", (.239, .357, .502, .786), 0, _PC, _FA),
                ("Oneri finanziari / MOL", (.027, .097, .212, .473), 0, _OF, _EB)],
}


def fondo_garanzia(anni, settore):
    """Giudizio sui singoli indici. NON e' la classe finale: quella dipende anche da Centrale Rischi e pregiudizievoli."""
    gr, righe = ("Alto", "Medio alto", "Medio", "Medio basso", "Basso"), []
    ks = list(anni)[-2:]
    for nome, lim, su, num, den in MCC[settore]:
        celle = []
        for a in ks:
            y = {**{k: 0 for k in VOCI}, **anni[a]}
            n, d = num(y), den(y)
            if d <= 0:  # MOL o PN negativi: giudizio peggiore; rimanenze o debiti nulli: indice non applicabile
                celle.append("Basso (denominatore negativo)" if ("MOL" in nome or "netto" in nome) else "n.d.")
                continue
            x = n / d
            pos = next((i for i, z in enumerate(lim) if (x >= z if su else x <= z)), 4)
            celle.append(f"{x:.3f} {gr[pos]}".replace(".", ","))
        righe.append(f"| {nome} | " + " | ".join(celle) + " |")
    return "| Indice | " + " | ".join(ks) + " |\n|---|" + "---|" * len(ks) + "\n" + "\n".join(righe)


def segnali(anni, B, R, I):
    """Fatti che il bilancio mostra. Non sono diagnosi: dicono cosa verificare e con quale documento."""
    ks, o = list(anni), []
    t = len(ks) - 1
    v = lambda c: c[t].v
    pn, cap, a = v(R["pn"]), v(B["capitale"]), ks[t]
    if pn < 0:
        o.append(("ALTO", f"{a}: patrimonio netto negativo ({pn:,.0f}). Verificare artt. 2482-ter / 2447 c.c., causa di scioglimento art. 2484 n. 4, eventuale sospensione applicata in passato."))
    elif cap and cap - pn > cap / 3:
        o.append(("ALTO", f"{a}: perdite oltre un terzo del capitale (PN {pn:,.0f}, capitale {cap:,.0f}). Verificare artt. 2482-bis / 2446 c.c."))
    if v(R["ebitda"]) <= 0:
        o.append(("ALTO", f"{a}: EBITDA non positivo: la gestione caratteristica non genera risorse per servire il debito."))
    cur, icr, pe = I["current"][0][t].v, I["icr"][0][t].v, I["pfn_ebitda"][0][t].v
    if cur is not None and cur < 1:
        o.append(("MEDIO", f"{a}: attivo corrente inferiore alle passività correnti ({cur:.2f}). Serve lo scadenzario: il bilancio non dice cosa è scaduto."))
    if icr is not None and icr < 2:
        o.append(("MEDIO", f"{a}: EBITDA copre gli oneri finanziari {icr:.2f} volte."))
    if pe is not None and pe > 5:
        o.append(("MEDIO", f"{a}: PFN/EBITDA {pe:.1f}x, oltre la prassi bancaria usuale (4-5x)."))
    if t:
        ricavi, crediti = B["ricavi"], B["crediti_clienti"]
        if ricavi[t - 1].v > 0 and crediti[t - 1].v > 0:
            dr, dc = ricavi[t].v / ricavi[t - 1].v - 1, crediti[t].v / crediti[t - 1].v - 1
            if dc > dr + 0.15:
                o.append(("MEDIO", f"{a}: crediti clienti {dc:+.0%} con ricavi {dr:+.0%}. Chiedere scadenzario e fondo svalutazione."))
        if v(B["ammortamenti"]) == 0 and v(R["fisso"]) - v(B["immob_finanziarie"]) > 0:
            o.append(("MEDIO", f"{a}: immobilizzazioni presenti ma ammortamenti a zero: verificare se sospesi (e riserva indisponibile)."))
    return o


def analizza(src, cartella, mcc=None):
    st = leggi_json(src)
    anni = dict(sorted(st["anni"].items()))
    sconosciute = {k for y in anni.values() for k in y} - set(VOCI) - set(CONTROLLO)
    if sconosciute:
        sys.exit(f"Voci non riconosciute in {src}: {sorted(sconosciute)}")
    err = controlla(anni)
    if err:
        print("BILANCIO NON QUADRATO: correggere la lettura prima di proseguire.\n  " + "\n  ".join(err))
        sys.exit(2)
    d = Path(cartella)
    d.mkdir(parents=True, exist_ok=True)
    cart = Cartella(d / "analisi-bilancio.xlsx", ["Bilancio", "Riclassificato", "Indici"])
    B, R, I = indici(cart, anni)
    cart.chiudi()
    ks, sg = list(anni), segnali(anni, B, R, I)
    et = {"vdp": "Valore della produzione", "va": "Valore aggiunto", "ebitda": "EBITDA", "ebit": "EBIT", "ebt": "Risultato ante imposte", "utile": "Utile (perdita)",
          "attivo": "Totale attivo", "pn": "Patrimonio netto", "deb_fin": "Debiti finanziari", "pfn": "PFN (positiva = debito)", "ccno": "Circolante commerciale netto"}
    tab = {
        "riclassificato": tabella_md(["€"] + ks, [("Ricavi", [c.v for c in B["ricavi"]], "eur")] + [(e, [c.v for c in R[k]], "eur") for k, e in et.items()]),
        "indici": tabella_md(["Indice"] + ks, [(voce, [c.v for c in celle], f) for celle, f, voce in I.values()]),
    }
    if mcc:
        tab["fondo_garanzia"] = fondo_garanzia(anni, mcc)
        print("Fondo di garanzia, giudizio sui singoli indici (non è la classe finale, che si calcola sul portale MCC):\n" + tab["fondo_garanzia"] + "\n")
    val = {k: {ks[i]: c.v for i, c in enumerate(cc)} for k, cc in {**B, **R}.items()}
    val.update({k: {ks[i]: c.v for i, c in enumerate(x[0])} for k, x in I.items()})
    fmt = {k: x[1] for k, x in I.items()}
    scrivi_json(d / "analisi-bilancio.json", {"valori": val, "formati": fmt, "tabelle": tab, "segnali": sg, "avvisi": st.get("avvisi", [])})
    print(f"Quadrature OK. Scritti {d / 'analisi-bilancio.xlsx'} e .json\n")
    print(tab["riclassificato"], "\n\n" + tab["indici"], "\n")
    for liv, x in sg:
        print(f"[{liv}] {x}")
    for x in st.get("avvisi", []):
        print(f"[AVVISO] {x}")


def main():
    console_utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    e = s.add_parser("estrai"); e.add_argument("file", nargs="+"); e.add_argument("-o", required=True)
    m = s.add_parser("modello"); m.add_argument("-o", required=True)
    a = s.add_parser("analizza"); a.add_argument("storico"); a.add_argument("-o", required=True); a.add_argument("--mcc", choices=list(MCC), help="settore per gli indici del Fondo di garanzia: vedi references/business-plan.md")
    x = p.parse_args()
    if x.cmd == "estrai":
        d = estrai(x.file)
        scrivi_json(x.o, d)
        err = controlla(d["anni"])
        print(f"Scritto {x.o}: anni {', '.join(d['anni'])}. " + ("Quadrature OK." if not err else "DA CORREGGERE:\n  " + "\n  ".join(err)))
        for w in d["avvisi"]:
            print("[AVVISO]", w)
    elif x.cmd == "modello":
        scrivi_json(x.o, modello()); print("Scritto", x.o)
    else:
        analizza(x.storico, x.o, x.mcc)


if __name__ == "__main__":
    main()
