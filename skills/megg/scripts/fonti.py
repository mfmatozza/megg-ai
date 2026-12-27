#!/usr/bin/env python3
"""Legge norme, prassi, sentenze e bandi dalle fonti pubbliche ufficiali. Solo stdlib, Python 3.9+.

  python fonti.py norma "codice civile" --art 2482-bis
  python fonti.py norma "d.lgs. 14/2019" --art 3 --vigenza 2023-06-30
  python fonti.py ue 32006L0112 --art 168          (ultimo consolidato alla data)
  python fonti.py ue C-311/19                      (sentenza CGUE)
  python fonti.py prassi "holding iva" --ente "Agenzia delle Entrate" --anno 2026
  python fonti.py prassi --id "{GUID}"             (testo integrale)
  python fonti.py tributaria "inerenza" --merito --anno 2025
  python fonti.py cassazione 18501/2025 --testo
  python fonti.py cassazione --cerca "raddoppio dei termini" --sezione 5
  python fonti.py bandi "digitalizzazione" --regione Lazio
  python fonti.py test

Codici di uscita: 0 ok; 2 richiesta scritta male; 3 non trovato, abrogato o non vigente alla data;
4 fonte non raggiungibile o che rifiuta; 5 risposta dubbia, scartata. Con codice diverso da 0 il
testo NON va usato. Se una fonte blocca, aprirla nel browser: lo script non aggira nulla.
"""
import argparse
import datetime
import hashlib
import html
import json
import os
import re
import ssl
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

UA = "Mozilla/5.0 (compatible; fonti.py)"
NORMATTIVA = "https://api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/atto/dettaglio-atto-urn"
PORTALE = "https://www.normattiva.it/uri-res/N2Ls?"
DEF = "https://def.finanze.it/DocTribFrontend/"
CASS = "https://www.italgiure.giustizia.it/"
CELLAR = "http://publications.europa.eu/resource/celex/"
SPARQL = "https://publications.europa.eu/webapi/rdf/sparql"
BANDI = "https://www.incentivitalia.gov.it/open-data/incentivi/OpenData_Incentivi.json"
# italgiure non invia il certificato intermedio: se manca al sistema si scarica dalla CA e si
# accetta solo con questa impronta. La verifica TLS resta sempre attiva.
INTERMEDIO = ("http://tiTrust.crt.sectigo.com/TITrustTechnologiesOVCA.crt",
              "1bfd8702d8f9bb340f353820330c0bba7e522c63164c91f295414dac797f0863")


class Errore(Exception):
    def __init__(self, codice, messaggio):
        super().__init__(messaggio)
        self.codice = codice


# ------------------------------------------------------------------ rete e testo

def http(url, dati=None, testate=None, contesto=None, timeout=90):
    """(stato, corpo). I 4xx/5xx tornano al chiamante; la rete giù è un Errore 4."""
    req = urllib.request.Request(url, dati, {"User-Agent": UA, **(testate or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=contesto) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except (urllib.error.URLError, OSError) as e:
        motivo = getattr(e, "reason", e)
        if isinstance(motivo, ssl.SSLCertVerificationError) and url.startswith(CASS) and contesto is None:
            _, crt = http(INTERMEDIO[0])
            if hashlib.sha256(crt).hexdigest() != INTERMEDIO[1]:
                raise Errore(4, "certificato intermedio di italgiure diverso da quello atteso: usare il browser")
            ctx = ssl.create_default_context()
            ctx.load_verify_locations(cadata=crt)
            return http(url, dati, testate, ctx, timeout)
        raise Errore(4, "fonte non raggiungibile (%s): %s" % (motivo, url))


class _Testo(HTMLParser):
    BLOCCHI = {"p", "div", "br", "h1", "h2", "h3", "h4", "li", "tr", "table", "ul", "ol"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.salta, self.div = [], 0, []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "head"):
            self.salta += 1
        classe = dict(attrs).get("class") or ""
        inline = "ins-akn" in classe or "inline-element" in classe  # modifiche nel mezzo della frase
        if tag == "div":
            self.div.append(inline)
        if tag in self.BLOCCHI and not inline:
            self.out.append("\n")
        elif tag in ("td", "th"):
            self.out.append(" | ")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "head"):
            self.salta = max(0, self.salta - 1)
        inline = self.div.pop() if tag == "div" and self.div else False
        if tag in self.BLOCCHI and not inline:
            self.out.append("\n")

    def handle_data(self, dati):
        if not self.salta:
            self.out.append(re.sub(r"\s+", " ", dati))


def testo(sorgente):
    p = _Testo()
    p.feed(sorgente)
    p.close()
    righe = (re.sub(r"[ \t\xa0]+", " ", r).strip() for r in "".join(p.out).split("\n"))
    return "\n".join(r for r in righe if r)


def data_it(d):
    return d.strftime("%d/%m/%Y")


# ------------------------------------------------------------------ Normattiva

DPR = "decreto.del.presidente.della.repubblica"
DLGS = "decreto.legislativo"
RD = "regio.decreto"
TIPI = {
    "legge": "legge", "l": "legge", "dl": "decreto.legge", "decreto legge": "decreto.legge",
    "dlgs": DLGS, "dlg": DLGS, "dlvo": DLGS, "decreto legislativo": DLGS, "dpr": DPR,
    "decreto del presidente della repubblica": DPR, "decreto presidente della repubblica": DPR,
    "rd": RD, "regio decreto": RD, "legge costituzionale": "legge.costituzionale",
    "dpcm": "decreto.del.presidente.del.consiglio.dei.ministri",
    "dm": "decreto", "decreto ministeriale": "decreto", "decreto": "decreto",
}
# Atti il cui testo sta in un allegato dell'atto di approvazione: il corpo ha solo pochi articoli.
ALLEGATO = {
    (RD, 1942, 262): 2, (RD, 1942, 318): 1, (RD, 1941, 1368): 1, (RD, 1930, 1398): 1,
    (RD, 1940, 1443): 1, (RD, 1942, 267): 1, (DLGS, 1990, 346): 1, (DLGS, 1990, 347): 1,
    (DLGS, 2024, 173): 1, (DLGS, 2024, 174): 1, (DLGS, 2024, 175): 1, (DLGS, 2025, 33): 1,
    (DLGS, 2025, 123): 1, (DLGS, 2026, 10): 1, (DLGS, 2026, 117): 1, (DLGS, 2026, 141): 1,
}
# Testi unici tributari in vigore ma applicabili dal 1/1/2027: articolo sulla decorrenza.
DECORRENZA = {(2024, 173): 102, (2024, 174): 100, (2024, 175): 131, (2025, 33): 243,
              (2025, 123): 205, (2026, 10): 171, (2026, 117): 377, (2026, 141): 368}
ALIAS = {
    "costituzione|cost": ("costituzione", None, None),
    "codice civile|cc|cod civ": (RD, 1942, 262),
    "disposizioni di attuazione codice civile|disp att cc": (RD, 1942, 318),
    "codice penale|cp|cod pen": (RD, 1930, 1398),
    "codice di procedura civile|codice procedura civile|cpc": (RD, 1940, 1443),
    "disp att cpc": (RD, 1941, 1368),
    "codice di procedura penale|codice procedura penale|cpp": (DPR, 1988, 447),
    "legge fallimentare|l fall": (RD, 1942, 267),
    "codice della crisi|codice della crisi d'impresa|codice della crisi d'impresa e dell'insolvenza|ccii|cci":
        (DLGS, 2019, 14),
    "tuir|testo unico delle imposte sui redditi": (DPR, 1986, 917),
    "nuovo tuir|tuir 2027|tu imposte sui redditi": (DLGS, 2026, 117),
    "decreto iva|legge iva": (DPR, 1972, 633),
    "tu iva|testo unico iva": (DLGS, 2026, 10),
    "tu accertamento|tu adempimenti e accertamento": (DLGS, 2026, 141),
    "tu sanzioni|tu sanzioni tributarie": (DLGS, 2024, 173),
    "tu tributi erariali minori": (DLGS, 2024, 174),
    "tu giustizia tributaria": (DLGS, 2024, 175),
    "tu versamenti e riscossione|tu riscossione": (DLGS, 2025, 33),
    "tu registro 2027|tu registro e altri tributi indiretti": (DLGS, 2025, 123),
    "tur|testo unico registro|testo unico dell'imposta di registro": (DPR, 1986, 131),
    "tus|testo unico successioni": (DLGS, 1990, 346),
    "decreto accertamento": (DPR, 1973, 600), "decreto riscossione": (DPR, 1973, 602),
    "decreto irap": (DLGS, 1997, 446), "statuto del contribuente": ("legge", 2000, 212),
    "processo tributario": (DLGS, 1992, 546), "reati tributari": (DLGS, 2000, 74),
    "codice del terzo settore|cts": (DLGS, 2017, 117), "antiriciclaggio": (DLGS, 2007, 231),
    "tub|testo unico bancario": (DLGS, 1993, 385), "tuf|testo unico della finanza": (DLGS, 1998, 58),
    "tusl|testo unico sicurezza": (DLGS, 2008, 81), "codice privacy": (DLGS, 2003, 196),
    "codice del consumo": (DLGS, 2005, 206), "codice dei contratti pubblici|codice appalti": (DLGS, 2023, 36),
    "tusp|testo unico societa partecipate": (DLGS, 2016, 175), "revisione legale": (DLGS, 2010, 39),
}
ALIAS = {k: v for nomi, v in ALIAS.items() for k in nomi.split("|")}


def leggi_atto(s):
    """'D.Lgs. n. 14/2019' -> ('decreto.legislativo', 2019, 14)."""
    n = re.sub(r"\s+", " ", s.lower().replace(".", " ").replace("’", "'").replace("à", "a")).strip()
    n = re.sub(r"\bn (?=\d)", "", n)
    n = re.sub(r"\b((?:[a-z] )+[a-z])\b(?=[ ]|$)", lambda m: m.group(1).replace(" ", ""), n)  # "c p c" -> "cpc"
    n = re.sub(r"^d ?(?:lgs|leg vo)\b", "dlgs", n)
    if n in ALIAS:
        return ALIAS[n]
    m = re.fullmatch(r"(.+?) (?:\d{1,2}°? [a-z]+ (?P<a1>\d{4}),? )?(?P<num>\d+)"
                     r"(?: ?/ ?(?P<a2>\d{4}|\d{2})| del (?P<a3>\d{4}))?", n)
    if m:
        tipo = TIPI.get(m.group(1).replace("-", " ").strip())
        anno = m.group("a1") or m.group("a2") or m.group("a3")
        if tipo and anno:
            anno = int(anno)
            if anno < 100:  # "633/72"
                anno += 1900 if anno > datetime.date.today().year % 100 else 2000
            return tipo, anno, int(m.group("num"))
    raise Errore(2, "atto non riconosciuto: %r. Esempi: \"d.lgs. 14/2019\", \"dpr 633/1972\", \"l. 212/2000\", "
                    "oppure un alias: %s" % (s, ", ".join(sorted(ALIAS))))


SUFFISSI = ("(?:un|duo|ter|quater|quin|quinquies|sex|sexies|septies|octies|novies)?(?:decies|vicies|tricies)"
            "(?:semel|bis|ter|quater|quinquies|sexies|septies|octies|novies)?"
            "|bis|ter|quater|quinquies|sexies|septies|octies|novies|nonies")
NUM_ART = r"(\d+)(?:[ \-.]*(%s))?(?:[ \-.]?(\d+)(?!\d))?" % SUFFISSI


def leggi_art(s):
    """'19-bis1' -> '19bis.1' (forma dell'URN)."""
    m = re.fullmatch(r"(?:art(?:icolo|\.)?\s*)?" + NUM_ART, s.strip().lower())
    if not m or (m.group(3) and not m.group(2) and "." not in s):
        raise Errore(2, "articolo non riconosciuto: %r (esempi: 2086, 2482-bis, 19-bis1, 25-octies.1). "
                        "Commi e lettere non si indicano: si legge l'articolo intero" % s)
    return m.group(1) + (m.group(2) or "") + ("." + m.group(3) if m.group(3) else "")


INTESTAZIONE = re.compile(r"^\W*art(?:icolo|\.)?\s*" + NUM_ART + r"(?![\d/])", re.I | re.M)


def cerca_intestazione(t):
    m = INTESTAZIONE.search(t)
    if not m:
        return None, 0
    # senza suffisso un numero dopo spazio ("Art. 5 2. ...") è già testo, non un decimale
    dec = m.group(3) if m.group(3) and (m.group(2) or re.search(r"\d\.\d+$", m.group(0))) else None
    return m.group(1) + (m.group(2) or "").lower() + ("." + dec if dec else ""), m.start()


def data_api(v):
    v = str(v or "0")
    return datetime.datetime.strptime(v, "%Y%m%d").date() if re.fullmatch(r"(19|20)\d{6}", v) else None


def da_api(urn, tipo, anno, numero, art, allegato):
    """Risposta delle API Open Data, o None se il servizio è guasto (dà a tratti HTTP 500 per molti minuti)."""
    stato, corpo = http(NORMATTIVA, json.dumps({"urn": urn}).encode(), {"Content-Type": "application/json"})
    if stato >= 500:
        return None
    try:
        r = json.loads(corpo.decode("utf-8"))
    except ValueError:
        raise Errore(4, "Normattiva ha risposto HTTP %s senza dati leggibili" % stato)
    if stato == 404:
        if "atto non trovato" in (r.get("message") or ""):
            raise Errore(3, "atto non trovato su Normattiva: %s" % urn)
        raise Errore(3, "l'art. %s non esiste in %s %s/%s (%s). Se l'atto approva un testo allegato, provare "
                        "--allegato 1 (o 2...); 0 = corpo dell'atto"
                     % (art, tipo.replace(".", " "), numero, anno, "allegato %d" % allegato if allegato else "corpo dell'atto"))
    if stato != 200:
        raise Errore(4, "Normattiva ha risposto HTTP %s: %s" % (stato, r.get("message")))
    dati = r.get("data") or {}
    a = dati.get("atto")
    if not a:
        titoli = [x.get("titolo", "?") for x in dati.get("lista") or [] if isinstance(x, dict)]
        raise Errore(5, "risposta ambigua, più atti con lo stesso numero e anno: %s. Usare il sito" % (titoli or "?"))
    if tipo != "costituzione" and (a.get("annoProvvedimento"), a.get("numeroProvvedimento")) != (anno, numero):
        raise Errore(5, "Normattiva ha restituito un altro atto: %s" % a.get("titolo"))
    return a


MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()


def da_portale(urn, tipo, anno, numero):
    """Stessi dati dalla pagina pubblica. Se non trova, il portale mostra l'art. 1 o un ALTRO atto con HTTP 200:
    qui si controlla l'atto, in leggi_norma l'articolo e la data."""
    stato, corpo = http(PORTALE + urn)
    pagina = corpo.decode("utf-8", "replace")
    inizio = pagina.find('<div class="bodyTesto">')
    fine = pagina.find('<div class="d-flex justify-content-between', inizio)
    titolo = re.search(r"<title>\s*(.*?)\s*- Normattiva", pagina, re.S)
    if stato != 200 or not titolo or inizio < 0 or fine < 0:
        raise Errore(4, "Normattiva non risponde (API in errore, portale HTTP %s). Riprovare o aprire %s"
                     % (stato, PORTALE + urn))
    titolo = " ".join(html.unescape(titolo.group(1)).split())
    m = re.fullmatch(r"(.+?) (\d{1,2})°? ([a-z]+) (\d{4}), n\. (\d+)", titolo)
    a = {"portale": True, "titolo": titolo, "articoloHtml": pagina[inizio:fine]}
    if tipo == "costituzione":
        if not titolo.upper().startswith("COSTITUZIONE"):
            raise Errore(5, "Normattiva ha restituito un altro atto: %s" % titolo)
    elif not m or (m.group(1).lower().replace("-", " "), int(m.group(4)), int(m.group(5))) != (
            tipo.replace(".", " "), anno, numero):
        raise Errore(3, "atto non trovato: chiesto %s %s/%s, il portale mostra %s"
                     % (tipo.replace(".", " "), numero, anno, titolo))
    else:
        a.update(giornoProvvedimento=int(m.group(2)), meseProvvedimento=MESI.index(m.group(3)) + 1)
    vigore = re.search(r'<div class="vigore.*?</div>', pagina, re.S)
    vigore = testo(vigore.group(0)) if vigore else ""
    for chiave, parola in (("articoloDataInizioVigenza", "dal"), ("articoloDataFineVigenza", "al")):
        m = re.search(r"\b%s:\s*(\d{1,2})-(\d{1,2})-(\d{4})" % parola, vigore)
        a[chiave] = "%s%02d%02d" % (m.group(3), int(m.group(2)), int(m.group(1))) if m else "0"
    return a


def leggi_norma(atto, art, vigenza=None, allegato=None):
    """Articolo di Normattiva alla data; solleva Errore se la risposta non è proprio quella chiesta."""
    tipo, anno, numero = leggi_atto(atto)
    art = leggi_art(art)
    vig = vigenza or datetime.date.today()
    if allegato is None:
        allegato = ALLEGATO.get((tipo, anno, numero), 0)

    def urn(quando):
        base = "costituzione:1947-12-27" if tipo == "costituzione" else "%s:%s;%s" % (tipo, quando, numero)
        # !vig sempre presente: senza, Normattiva dà l'ULTIMA versione, anche futura
        return "urn:nir:stato:%s%s~art%s!vig=%s" % (base, ":%d" % allegato if allegato else "", art, vig)

    a = da_api(urn(anno), tipo, anno, numero, art, allegato)
    if a is None:
        a = da_portale(urn(anno), tipo, anno, numero)
    quando = anno
    if a.get("meseProvvedimento") and a.get("giornoProvvedimento"):
        quando = "%d-%02d-%02d" % (anno, a["meseProvvedimento"], a["giornoProvvedimento"])
    url = PORTALE + urn(quando)
    t = testo(a.get("articoloHtml") or "")
    trovato, inizio_testo = cerca_intestazione(t)
    if (trovato or "").replace("nonies", "novies") != art.replace("nonies", "novies"):  # grafie equivalenti
        # il portale, se l'articolo non c'è, mostra il primo dell'atto: vale come "non trovato"
        raise Errore(3 if a.get("portale") else 5, "chiesto l'art. %s ma il testo ricevuto è intestato %s: scartato. Controllare a mano: %s"
                     % (art, "all'art. " + trovato if trovato else "senza numero di articolo", url))
    t = t[inizio_testo:]  # via le formule di promulgazione prima dell'art. 1
    da, a_ = data_api(a.get("articoloDataInizioVigenza")), data_api(a.get("articoloDataFineVigenza"))
    if "NON ANCORA ESISTENTE O VIGENTE" in t:
        raise Errore(3, "l'art. %s non era ancora in vigore al %s%s. %s"
                     % (art, data_it(vig), " (lo è dal %s)" % data_it(a_ + datetime.timedelta(1)) if a_ else "", url))
    if (da and vig < da) or (a_ and vig > a_):
        raise Errore(5, "la versione ricevuta (%s - %s) non copre il %s: scartata. %s" % (da, a_, vig, url))
    corpo_art = t.split("AGGIORNAMENTO (")[0]
    if len(corpo_art) < 600 and re.search(
            r"(ARTICOLO|PROVVEDIMENTO|LEGGE|DECRETO|CODICE|TESTO UNICO)[^.]{0,40}"
            r"(ABROGAT|SOPPRESS|NON CONVERTIT|DECADUT|ANNULLAT)", corpo_art):
        prima = " Ultimo testo prima: --vigenza %s." % (da - datetime.timedelta(1)) if da else ""
        raise Errore(3, "al %s l'articolo non è in vigore: %s%s %s"
                     % (data_it(vig), " ".join(corpo_art.split()), prima, url))
    avvisi = []
    citata = re.search(r"\b(\d{1,2})°? (%s) \d{4}" % "|".join(MESI), atto.lower())
    if citata and " %d %s " % (int(citata.group(1)), citata.group(2)) not in " " + a.get("titolo", "").replace("°", ""):
        avvisi.append("la data citata (%s) NON è quella dell'atto: %s" % (citata.group(0), a.get("titolo")))
    if vig > datetime.date.today():
        avvisi.append("data futura: testo secondo le modifiche già pubblicate a oggi, può ancora cambiare")
    if a_:
        avvisi.append("questa versione vale fino al %s: poi il testo cambia o è abrogato. Rileggere con --vigenza %s"
                      % (data_it(a_), a_ + datetime.timedelta(1)))
    if tipo == DLGS and allegato == 1 and (anno, numero) in DECORRENZA and vig < datetime.date(2027, 1, 1):
        avvisi.append("testo unico in vigore ma applicabile solo dal 01/01/2027 (suo art. %d, da rileggere): "
                      "al %s si applicano ancora le norme precedenti" % (DECORRENZA[anno, numero], data_it(vig)))
    if not da:
        avvisi.append("Normattiva non dichiara la data di inizio di questa versione: verificarla sul sito")
    return {"titolo": a.get("titolo", ""), "oggetto": " ".join((a.get("sottoTitolo") or "").split()), "art": art,
            "allegato": allegato, "vig": vig, "da": da, "a": a_, "testo": t, "url": url, "avvisi": avvisi}


def cmd_norma(o):
    n = leggi_norma(o.atto, o.art, o.vigenza, o.allegato)
    print(" - ".join(x for x in (n["titolo"], n["oggetto"]) if x))
    print("Art. %s%s | testo vigente al %s | versione dal %s %s" % (
        n["art"], " (allegato %d)" % n["allegato"] if n["allegato"] else "", data_it(n["vig"]),
        data_it(n["da"]) if n["da"] else "?", "al " + data_it(n["a"]) if n["a"] else "senza termine"))
    print("Fonte: " + n["url"])
    for a in n["avvisi"]:
        print("ATTENZIONE: " + a)
    print("Legenda: ((...)) = parole introdotte dall'ultima modifica\n\n" + n["testo"])


# ------------------------------------------------------------------ Unione europea

def cellar(celex):
    stato, corpo = http(CELLAR + urllib.parse.quote(celex), None,
                        {"Accept": "application/xhtml+xml, text/html;q=0.9", "Accept-Language": "ita"})
    if stato == 404:
        raise Errore(3, "CELEX %s non trovato, o senza testo HTML in italiano" % celex)
    if stato != 200:
        raise Errore(4, "Cellar ha risposto HTTP %s per %s" % (stato, celex))
    return testo(corpo.decode("utf-8", "replace"))


def consolidati(celex):
    q = ('PREFIX cdm: <http://publications.europa.eu/ontology/cdm#> SELECT DISTINCT ?c WHERE { ?w '
         'cdm:resource_legal_id_celex ?c . FILTER(STRSTARTS(STR(?c),"0%s-")) } ORDER BY ?c' % celex[1:])
    stato, corpo = http(SPARQL + "?" + urllib.parse.urlencode(
        {"query": q, "format": "application/sparql-results+json"}))
    if stato != 200:
        raise Errore(4, "elenco dei testi consolidati non disponibile (HTTP %s)" % stato)
    return [b["c"]["value"] for b in json.loads(corpo.decode("utf-8"))["results"]["bindings"]]


def leggi_ue(rif, art=None, vigenza=None, originale=False):
    """(celex letto, testo, avvisi)."""
    celex = rif.strip().upper()
    m = re.fullmatch(r"([CT])-(\d+)/(\d{2})(?: ?P)?", celex)
    if m:
        anno = int(m.group(3))
        celex = "6%d%sJ%04d" % (anno + (1900 if anno > 52 else 2000), m.group(1), int(m.group(2)))
    if not re.fullmatch(r"[0-9CE]\d{4}[A-Z]{1,2}\d{4}(\(\d+\))?(-\d{8})?", celex):
        raise Errore(2, "CELEX non riconosciuto: %r (es. 32006L0112, 02006L0112-20250101, 62019CJ0311, C-311/19)" % rif)
    vig, avvisi = vigenza or datetime.date.today(), []
    if celex[0] == "3" and not originale:
        limite = "0%s-%s" % (celex[1:], vig.strftime("%Y%m%d"))
        tutti = consolidati(celex)
        validi = [c for c in tutti if c <= limite]
        if validi:
            celex = validi[-1]
            avvisi.append("testo consolidato (valore documentale, fa fede la Gazzetta ufficiale UE)")
        else:
            avvisi.append("nessun consolidato alla data: testo originale. Verificare eventuali modifiche")
        dopo = [c[-8:] for c in tutti if c > limite]
        if dopo:
            avvisi.append("esistono consolidati successivi alla data: " + ", ".join(dopo))
    elif celex[0] == "3":
        avvisi.append("testo originale: NON contiene le modifiche successive")
    t = cellar(celex)
    if art:
        num = r"%s(?:\s*[- ]?\s*%s)?" % (r"\d+", "(?:" + SUFFISSI + ")")
        # un titolo dentro una cella ("|" sopra) è una tavola di concordanza, non un articolo
        titoli = list(re.finditer(r"(?<!\|\n)^Articolo (%s)$" % num, t, re.M | re.I))
        voluto = re.sub(r"[\s-]", "", art.lower())
        pos = [i for i, x in enumerate(titoli) if re.sub(r"[\s-]", "", x.group(1).lower()) == voluto]
        if not pos:
            raise Errore(3, "art. %s non trovato in %s" % (art, celex))
        if len(pos) > 1:
            raise Errore(5, "art. %s compare %d volte in %s (atto modificativo o allegati): leggere tutto con --tutto"
                         % (art, len(pos), celex))
        t = t[titoli[pos[0]].start():titoli[pos[0] + 1].start() if pos[0] + 1 < len(titoli) else len(t)]
        t = re.split(r"\n(?=ALLEGAT[OI]\b)", t)[0]
    if "►" in t:
        avvisi.append("►M1, ►C1... e ▼ segnano quale atto ha modificato o rettificato il passo")
    return celex, re.sub(r"^\|\n", "", t, flags=re.M).strip(), avvisi


def cmd_ue(o):
    celex, t, avvisi = leggi_ue(o.celex, o.art, o.vigenza, o.originale)
    print("CELEX %s\nFonte: https://eur-lex.europa.eu/legal-content/IT/TXT/?uri=CELEX:%s\nLetto da: %s%s"
          % (celex, celex, CELLAR, celex))
    for a in avvisi:
        print("ATTENZIONE: " + a)
    if not (o.art or o.tutto) and len(t) > 60000:
        print("\nTesto di %d caratteri: indicare --art N oppure --tutto. Inizio:\n\n%s\n[...]" % (len(t), t[:3000]))
    else:
        print("\n" + t)


# ------------------------------------------------------------------ def.finanze.it (CeRDEF)

def def_xml(pagina, variabile):
    m = re.search(r"var\s+%s\s*=\s*'((?:[^'\\]|\\.)*)'" % variabile, pagina, re.S)
    if not m or not m.group(1).strip():
        errore = re.search(r'class="errato"[^>]*>([^<]*)', pagina)
        raise Errore(4, "def.finanze.it: %s" % (
            errore and errore.group(1).strip() or "risposta non riconosciuta. In una ricerca: cambiare parole o togliere un filtro. In una lettura: documento diviso in più parti"))
    controllo = {"n": "\n", "r": "\r", "t": "\t"}
    xml = re.sub(r"\\(u[0-9a-fA-F]{4}|.)", lambda x: chr(int(x.group(1)[1:], 16)) if len(x.group(1)) > 1
                 else controllo.get(x.group(1), x.group(1)), m.group(1), flags=re.S)
    try:
        return ET.fromstring(re.sub(r"^\s*<\?xml[^>]*\?>", "", xml))
    except ET.ParseError as e:
        raise Errore(4, "XML di def.finanze.it non leggibile: %s" % e)


def def_cerca(ambito, o):
    if not (o.parole or o.numero or o.tipo or o.anno):
        raise Errore(2, "indicare parole, --numero, --tipo, --anno oppure --id")
    if o.parole and not o.frase:  # il motore rifiuta "6-bis" e le ricerche che iniziano con una cifra
        parole = re.sub(r"(?<=\d)-(?=\w)", " ", o.parole).split()
        o.parole = " ".join(sorted(parole, key=lambda x: x[0].isdigit()))
    campi = {"js_enabled": "1", "tipoComplessitaRicerca": "avanzata", "tipoRicerca": "RA", "device": "D",
             "ricercaAreaRiservata": "false", "ambitoRicerca": ambito, "parole": o.parole or "",
             "tipoCriterioRicerca": "2" if o.frase else "0", "tipo_ord": "RANK" if o.rilevanza else "DATA",
             "tipoEstremi": (o.tipo or "").capitalize(), "numero": o.numero or "", "ente": o.ente or "",
             "superEnte": "Tutte le Corti di giustizia tributaria di primo e secondo grado"
                          if getattr(o, "merito", False) else "", "materiaFiscale": "", "classificazioneArgomento": ""}
    for lato, giorno, mese in (("Da", "01", "01"), ("A", "31", "12")):
        campi.update({"giornoDataEmissione" + lato: giorno if o.anno else "",
                      "meseDataEmissione" + lato: mese if o.anno else "",
                      "annoDataEmissione" + lato: str(o.anno or ""),
                      "dataEmissione" + lato: "%s/%s/%s" % (giorno, mese, o.anno) if o.anno else ""})
    azione = {"P": "executeAdvancedPrassiSearch.do", "G": "executeAdvancedGiurisprudenzaSearch.do"}[ambito]
    stato, corpo = http(DEF + azione, urllib.parse.urlencode(campi, encoding="cp1252", errors="replace").encode())
    if stato != 200:
        raise Errore(4, "def.finanze.it ha risposto HTTP %s" % stato)
    radice = def_xml(corpo.decode("cp1252", "replace"), "xmlResult")
    totale = radice.findtext("contatori/contatore" + {"P": "Prassi", "G": "Giurisprudenza"}[ambito])
    voci = [(p.get("idProvvedimento"), " ".join((p.findtext("estremi") or "").split()),
             " ".join(testo("".join(x.itertext())) for x in p.iterfind("titoliProvvedimento/titoloProvvedimento")))
            for p in radice.iterfind("risultati/Provvedimento")]
    if totale is None or (not voci and totale != "0"):
        raise Errore(4, "elenco di def.finanze.it non leggibile: il formato può essere cambiato")
    return int(totale), voci


def def_leggi(ambito, guid):
    if not re.fullmatch(r"\{?[0-9A-Fa-f-]{36}\}?", guid):
        raise Errore(2, "identificativo non valido: copiarlo dalla ricerca, con le graffe")
    pagina = {"P": "getPrassiDetail.do", "G": "getGiurisprudenzaDetail.do"}[ambito]
    url = DEF + pagina + "?id=" + urllib.parse.quote("{%s}" % guid.strip("{}"))
    stato, corpo = http(url)
    if stato != 200:
        raise Errore(3, "documento non trovato su def.finanze.it (HTTP %s): %s" % (stato, url))
    try:
        p = def_xml(corpo.decode("cp1252", "replace"), {"P": "xmlParteUnica", "G": "xmlDettaglio"}[ambito])
    except Errore as e:
        raise Errore(4, "%s. Aprire nel browser: %s" % (e, url))
    estremi = p.findtext(".//estremi" + ("Prassi" if ambito == "P" else "")) or ""
    if not estremi.strip():
        raise Errore(4, "documento di def.finanze.it non leggibile: %s" % url)
    parti = [testo(e.text) for e in p.iter()
             if e.tag in ("oggetto", "sintesi", "intitolazione", "massima", "testo") and e.text]
    pdf = sorted(set(re.findall(r'getContent\.do\?id=\{[0-9A-F-]+\}', "".join(p.itertext()))))
    if pdf and len(" ".join(parti)) < 1500:
        raise Errore(4, "%s: qui c'è solo il titolo, il testo è nel PDF, da aprire e leggere: %s" % (" ".join(estremi.split()), " ".join(DEF + x for x in pdf)))
    parti += ["PDF ufficiale (il testo sopra può essere incompleto): " + DEF + x for x in pdf]
    return " ".join(estremi.split()), url, "\n\n".join(x for x in parti if x)


def cmd_def(o):
    if o.id:
        estremi, url, t = def_leggi(o.ambito, o.id)
        print("%s\nFonte: %s\n\n%s" % (estremi, url, t or "[testo assente: aprire la fonte, può esserci un PDF]"))
        return
    totale, voci = def_cerca(o.ambito, o)
    if not voci:
        raise Errore(3, "nessun documento con questi criteri su def.finanze.it (non prova che non esista altrove; il merito tributario "
                        "arriva in ritardo di mesi: per l'anno in corso usare la banca dati della giustizia tributaria)")
    print("%d documenti, mostrati %d. Testo: ripetere il comando con --id" % (totale, min(o.max, len(voci))))
    for guid, estremi, titolo in voci[:o.max]:
        print("\n- %s\n  %s\n  --id \"%s\"" % (estremi, titolo or "(senza titolo)", guid))


# ------------------------------------------------------------------ Cassazione (SentenzeWeb)

def solr(q, righe, campi, ordine="pd desc"):
    dati = urllib.parse.urlencode({"q": q, "rows": righe, "fl": campi, "sort": ordine, "wt": "json"}).encode()
    stato, corpo = http(CASS + "sncass/isapi/hc.dll/sn.solr/sn-collection/select?app.query", dati)
    try:
        r = json.loads(corpo.decode("utf-8"))["response"]
        return r["numFound"], r["docs"]
    except (ValueError, KeyError):
        raise Errore(4, "SentenzeWeb ha risposto HTTP %s senza dati: usare il browser, %ssncass/" % (stato, CASS))


def primo(v):
    return str(v[0] if isinstance(v, list) and v else v or "")


def cassazione(numero, anno, penale=False, con_testo=False):
    archivio = "snpen" if penale else "snciv"
    campi = "id,numdec,anno,datdep,szdec,tipoprov,materia,kind,filename,ocrdis" + (",ocr" if con_testo else "")
    _, docs = solr('kind:"%s" AND (numdec:%d OR numdec:%05d) AND anno:%d' % (archivio, numero, numero, anno), 10, campi)
    docs = [d for d in docs if int(primo(d.get("numdec")) or 0) == numero and primo(d.get("anno")) == str(anno)]
    if not docs:
        _, primi = solr('kind:"%s"' % archivio, 1, "datdep", "pd asc")
        inizio = primo(primi[0].get("datdep")) if primi else "?"
        raise Errore(3, "%s %d/%d non è in SentenzeWeb, che copre solo circa 5 anni (prima decisione: %s). Se è "
                        "anteriore o recentissima NON prova che non esista: provare 'tributaria --numero', o il browser"
                     % ("Cass. pen." if penale else "Cass. civ.", numero, anno, inizio))
    return docs


def stampa_cass(d):
    dep = primo(d.get("datdep"))
    nome = re.sub(r"\.pdf$", ".clean.pdf", primo(d.get("filename")))
    print("\n- Cass. %s, sez. %s, %s n. %s/%s, dep. %s/%s/%s - %s\n  PDF: %sxway/application/nif/clean/hc.dll?"
          "verbo=attach&db=%s&id=%s" % ("pen." if primo(d.get("kind")) == "snpen" else "civ.", primo(d.get("szdec")),
          primo(d.get("tipoprov")).lower(), int(primo(d.get("numdec"))), primo(d.get("anno")), dep[6:], dep[4:6],
          dep[:4], primo(d.get("materia")) or "materia non indicata", CASS, primo(d.get("kind")), nome))
    if d.get("ocrdis"):
        print("  Dispositivo (OCR): " + " ".join(primo(d["ocrdis"]).split()))
    if d.get("ocr"):
        print("\n" + primo(d["ocr"]))


def cmd_cassazione(o):
    if o.cerca:
        archivio = "snpen" if o.penale else "snciv"
        parole = re.sub(r'["\\]', " ", o.cerca)
        q = 'kind:"%s" AND ocr:("%s")' % (archivio, parole)
        if o.sezione:
            q += ' AND szdec:"%s"' % re.sub(r"\W", "", o.sezione)
        totale, docs = solr(q, o.max, "id,numdec,anno,datdep,szdec,tipoprov,materia,kind,filename")
        if not docs:
            raise Errore(3, "nessuna decisione con la frase esatta %r negli ultimi 5 anni circa" % o.cerca)
        print("%d decisioni con la frase esatta, le più recenti:" % totale)
    else:
        m = re.fullmatch(r"(?:n\.? ?)?(\d+)/(\d{4})", (o.numero or "").strip())
        if not m:
            raise Errore(2, "indicare NUMERO/ANNO (es. 18501/2025) oppure --cerca \"frase\"")
        docs = cassazione(int(m.group(1)), int(m.group(2)), o.penale, o.testo)
        print("Testo OCR, copia non ufficiale: per citazioni letterali controllare il PDF.")
    for d in docs:
        stampa_cass(d)


# ------------------------------------------------------------------ bandi (Incentivi Italia, CC BY 4.0)

def scarica_bandi():
    f = os.path.join(tempfile.gettempdir(), "fonti-incentivi-%s.json" % datetime.date.today())
    if not os.path.exists(f):
        stato, corpo = http(BANDI, timeout=300)
        if stato != 200:
            raise Errore(4, "Incentivi Italia ha risposto HTTP %s" % stato)
        json.loads(corpo.decode("utf-8"))  # mai tenere in cache un file troncato
        with open(f + ".tmp", "wb") as h:
            h.write(corpo)
        os.replace(f + ".tmp", f)
    with open(f, encoding="utf-8") as h:
        return json.load(h)


def cmd_bandi(o):
    oggi, parole = datetime.date.today().isoformat(), (o.parole or "").lower().split()
    trovati = []
    for b in scarica_bandi():
        tutto = " ".join(str(b.get(k) or "") for k in ("Titolo", "Descrizione", "Obiettivo_Finalita", "Costi_Ammessi",
                                                      "Settore_Attivita", "Soggetto_Concedente")).lower()
        if not all(p in tutto for p in parole):
            continue
        if o.regione and not any(o.regione.lower() in r.lower() for r in b.get("Regioni") or []):
            continue
        if not o.anche_chiusi and (b.get("Data_chiusura") or "9") < oggi:
            continue
        trovati.append(b)
    if not trovati:
        raise Errore(3, "nessun incentivo con questi criteri nel dataset di oggi")
    trovati.sort(key=lambda b: b.get("Data_chiusura") or "9")
    print("%d incentivi, mostrati %d (per scadenza). Dataset Incentivi Italia: orienta, ma requisiti, fondi "
          "residui e scadenze si leggono nel bando" % (len(trovati), min(o.max, len(trovati))))
    for b in trovati[:o.max]:
        print("\n- %s\n  %s | apertura %s | chiusura %s\n  forma: %s | beneficiari: %s | dimensione: %s\n  %s" % (
            " ".join((b.get("Titolo") or "?").split()), b.get("Soggetto_Concedente") or "?",
            b.get("Data_apertura") or "?", b.get("Data_chiusura") or "NON INDICATA (verificare se è ancora aperto)",
            ", ".join(b.get("Forma_agevolazione") or ["?"]), ", ".join(b.get("Tipologia_Soggetto") or ["?"]),
            ", ".join(b.get("Dimensione_beneficiari") or ["?"]), b.get("Link_istituzionale") or "link assente"))


# ------------------------------------------------------------------ controlli live

def cmd_test(o):
    G = datetime.date

    def norma(atto, art, frase, vig=None):
        assert frase.lower() in " ".join(leggi_norma(atto, art, vig)["testo"].split()).lower(), "manca: " + frase

    def rifiuta(codice, f, *a):
        try:
            f(*a)
        except Errore as e:
            assert e.codice == codice, "codice %s invece di %s: %s" % (e.codice, codice, e)
        else:
            raise AssertionError("doveva essere rifiutato")

    assert leggi_atto("D.Lgs. n. 14/2019") == (DLGS, 2019, 14) == leggi_atto("decreto legislativo 12 gennaio 2019, n. 14")
    assert leggi_atto("DPR 633/72") == (DPR, 1972, 633) and leggi_atto("c.p.c.") == (RD, 1940, 1443)
    assert leggi_atto("D.P.R. n. 445/2000") == (DPR, 2000, 445) == leggi_atto("dpr 28 dicembre 2000 n. 445")
    assert leggi_atto("d.l. 78/2010") == ("decreto.legge", 2010, 78) and leggi_atto("L. 212/2000")[0] == "legge"
    assert [leggi_art(x) for x in ("2482-bis", "19-bis1", "25 novies", "25-octies.1")] == [
        "2482bis", "19bis.1", "25novies", "25octies.1"]
    prove = [
        ("c.c. 2482-bis", norma, ("codice civile", "2482-bis", "diminuito di oltre un terzo")),
        ("c.c. 2086", norma, ("c.c.", "2086", "assetto organizzativo, amministrativo e contabile")),
        ("c.c. 2086 prima del CCII", norma, ("c.c.", "2086", "capo dell'impresa", G(2015, 1, 1))),
        ("c.p. 640", norma, ("codice penale", "640", "artifizi o raggiri")),
        ("c.p.c. 480", norma, ("cpc", "480", "precetto consiste nell'intimazione")),
        ("TUIR 109 al 30/6/2025", norma, ("TUIR", "109", "esercizio di competenza", G(2025, 6, 30))),
        ("TUIR 109 al 2/1/2027: abrogato", rifiuta, (3, leggi_norma, "TUIR", "109", G(2027, 1, 2))),
        ("DPR 633/72 19-bis1", norma, ("DPR 633/72", "19-bis1", "aeromobili", G(2026, 12, 26))),
        ("CCII 3", norma, ("codice della crisi", "3", "rilevazione tempestiva")),
        ("231/2001 25-novies", norma, ("d.lgs. 231/2001", "25-novies", "diritto d'autore")),
        ("231/2001 25-novies nel 2005: non esisteva", rifiuta,
         (3, leggi_norma, "d.lgs. 231/2001", "25-novies", G(2005, 1, 1))),
        ("DPR 633/72 art. 9999: inesistente", rifiuta, (3, leggi_norma, "dpr 633/1972", "9999", G(2026, 12, 26))),
        ("portale: TUIR 109 al 30/6/2025", lambda: _contiene(da_portale(
            "urn:nir:stato:%s:1986;917~art109!vig=2025-06-30" % DPR, DPR, 1986, 917)["articoloHtml"], "competenza"), ()),
        ("portale: d.lgs. 14/2024 (non esiste) non diventa la l. 14/2024", rifiuta,
         (3, da_portale, "urn:nir:stato:%s:2024;14~art1!vig=2026-12-26" % DLGS, DLGS, 2024, 14)),
        ("dir. 2013/34 art. 3", lambda: _contiene(leggi_ue("32013L0034", "3", G(2022, 12, 31))[1], "350 000"), ()),
        ("GDPR 33", lambda: _contiene(leggi_ue("32016R0679", "33")[1], "72 ore"), ()),
        ("Cass. civ. 18501/2025", lambda: _contiene(primo(cassazione(18501, 2025)[0]["datdep"]), "20250707"), ()),
        ("Cass. civ. 9008/2026 (numero sotto 10000)", lambda: _contiene(primo(cassazione(9008, 2026)[0]["anno"]), "2026"), ()),
        ("prassi AdE circ. 9/2026", lambda: _contiene(def_leggi("P", "{40EC7DA1-0000-CE17-8E7C-49247236BB79}")[0],
                                                      "21/10/2026 n. 9"), ()),
    ]
    falliti = 0
    for nome, f, args in prove:
        try:
            f(*args)
            print("ok      " + nome)
        except (Errore, AssertionError) as e:
            falliti += 1
            print("FALLITO %s: %s" % (nome, e))
        time.sleep(1)
    print("%d prove, %d fallite" % (len(prove), falliti))
    return 1 if falliti else 0


def _contiene(dove, cosa):
    assert cosa in dove, "manca: " + cosa


# ------------------------------------------------------------------ riga di comando

def giorno(s):
    try:
        return datetime.datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError("data non valida: %r (formato AAAA-MM-GG)" % s)


def main():
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="comando", required=True)
    c = s.add_parser("norma", help="articolo di una norma italiana da Normattiva, alla data")
    c.add_argument("atto")
    c.add_argument("--art", required=True)
    c.add_argument("--vigenza", type=giorno, help="AAAA-MM-GG, predefinita oggi")
    c.add_argument("--allegato", type=int, help="0 = corpo dell'atto, 1, 2... = allegati")
    c.set_defaults(f=cmd_norma)
    c = s.add_parser("ue", help="atto o sentenza UE da Cellar")
    c.add_argument("celex")
    c.add_argument("--art")
    c.add_argument("--vigenza", type=giorno)
    c.add_argument("--originale", action="store_true", help="testo pubblicato, senza modifiche")
    c.add_argument("--tutto", action="store_true")
    c.set_defaults(f=cmd_ue)
    for nome, ambito, aiuto in (("prassi", "P", "circolari, risoluzioni, interpelli (def.finanze.it)"),
                                ("tributaria", "G", "giurisprudenza tributaria (def.finanze.it)")):
        c = s.add_parser(nome, help=aiuto)
        c.add_argument("parole", nargs="?")
        c.add_argument("--id")
        c.add_argument("--tipo", help="Circolare, Risoluzione, Interpello | Sentenza, Ordinanza")
        c.add_argument("--numero")
        c.add_argument("--anno", type=int)
        c.add_argument("--ente", help='nome esatto, es. "Agenzia delle Entrate", "Corte di Cassazione"')
        c.add_argument("--frase", action="store_true", help="frase esatta")
        c.add_argument("--rilevanza", action="store_true", help="ordina per rilevanza e non per data")
        c.add_argument("--max", type=int, default=10)
        if ambito == "G":
            c.add_argument("--merito", action="store_true", help="solo corti tributarie di primo e secondo grado")
        c.set_defaults(f=cmd_def, ambito=ambito)
    c = s.add_parser("cassazione", help="decisioni della Cassazione da SentenzeWeb (ultimi 5 anni circa)")
    c.add_argument("numero", nargs="?", help="NUMERO/ANNO")
    c.add_argument("--cerca", help="frase esatta nel testo")
    c.add_argument("--sezione")
    c.add_argument("--penale", action="store_true")
    c.add_argument("--testo", action="store_true", help="stampa il testo OCR")
    c.add_argument("--max", type=int, default=10)
    c.set_defaults(f=cmd_cassazione)
    c = s.add_parser("bandi", help="incentivi aperti dagli open data di Incentivi Italia (scarica 30 MB al giorno)")
    c.add_argument("parole", nargs="?")
    c.add_argument("--regione")
    c.add_argument("--anche-chiusi", action="store_true")
    c.add_argument("--max", type=int, default=15)
    c.set_defaults(f=cmd_bandi)
    c = s.add_parser("test", help="controlli live sulle fonti")
    c.set_defaults(f=cmd_test)
    o = p.parse_args()
    try:
        return o.f(o) or 0
    except Errore as e:
        print("ERRORE: %s" % e, file=sys.stderr)
        return e.codice


if __name__ == "__main__":
    sys.exit(main())
