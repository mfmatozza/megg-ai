"""Controlli del motore. python tests/test_motore.py [--excel]   (--excel richiede Microsoft Excel su Windows)"""
import contextlib
import copy
import io
import subprocess
import sys
import tempfile
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(next((RADICE / "skills").glob("*/scripts"))))
import piano  # noqa: E402
from bilancio import VOCI, controlla  # noqa: E402
from foglio import leggi_json  # noqa: E402

ES = RADICE / "esempi"


def carica():
    d = leggi_json(ES / "piano.json")
    d["base"] = {k: v for k, v in leggi_json(ES / d["storico"])["anni"][d["anno_base"]].items() if k in VOCI}
    return d


def test_quadra_sempre():
    d = carica()
    for s in (1, 2, 3):
        v = piano.valori(d, s)
        assert max(abs(x) for x in v["sbilancio"]) < 0.01, (s, v["sbilancio"])


def test_quadra_anche_in_crisi():
    """Cassa negativa, perdite, contributi, soci: la quadratura non deve dipendere dal caso fortunato."""
    d = carica()
    d["ipotesi"]["soci_versamenti"]["v"] = [10000, 0, 0, 5000, 0]
    d["ipotesi"]["aumenti_capitale"]["v"] = [0, 30000, 0, 0, 0]
    v = piano.valori(d, extra={"ricavi": -0.5, "dso": 90, "tassi": 0.05})
    assert min(v["cassa"][1:]) < 0 and max(v["scoperto"]) > 0
    assert max(abs(x) for x in v["sbilancio"]) < 0.01


def mutuo_a_mano(imp, tasso, rate, mese, pre=0, francese=True):
    """Ammortamento rata per rata: {anno: (capitale, interessi)}. Controllo indipendente dalle formule chiuse del motore."""
    i, res, o = tasso / 12, imp, {}
    rata = imp * i / (1 - (1 + i) ** -rate)
    for k in range(1, pre + rate + 1):
        a = (mese + k - 1) // 12 + 1
        inter = res * i
        quota = 0 if k <= pre else rata - inter if francese else imp / rate
        res -= quota
        c, n = o.get(a, (0, 0)); o[a] = (c + quota, n + inter)
    assert abs(res) < 0.01
    return o


def test_mutuo_mensile():
    for mese, pre, metodo in ((1, 0, "francese"), (2, 12, "francese"), (12, 0, "francese"), (7, 18, "costante"), (3, 0, "costante")):
        d = carica()
        x = d["ipotesi"]["finanziamenti"][1]
        x.update(mese=mese, preammortamento_mesi=pre, metodo=metodo, durata=3)
        v, m = piano.valori(d), mutuo_a_mano(220_000, .052, 36, mese, pre, metodo == "francese")
        for t in range(1, 6):
            q, i = m.get(t, (0, 0))
            assert abs(v["mutuo2_quota"][t] - q) < 0.01 and abs(v["mutuo2_interessi"][t] - i) < 0.01, (mese, pre, metodo, t)


def test_pareggio_azzera_l_utile():
    d = startup()
    d["ipotesi"]["ricavi"][0].update(prezzo=[50] * 5, volume=[9000] * 5)
    d["ipotesi"]["ires"]["v"] = 0  # il pareggio comprende l'IRAP ma non l'IRES residua (dichiarato nel foglio Indici)
    bep = piano.valori(d)["bep"][3]
    d["ipotesi"]["ricavi"][0]["volume"] = [bep / 50] * 5
    assert abs(piano.valori(d)["utile"][3]) < 0.01


def test_costo_legato_alla_linea():
    """Collaboratori al 45% della loro linea: se la linea si azzera sparisce anche il costo."""
    d = startup(); ip = d["ipotesi"]
    senza = piano.valori(d)["ebitda"][3]
    ip["ricavi"].append({"nome": "Collaboratori", "prezzo": [40] * 5, "volume": [1000] * 5, "costo_var_pct": .45, "tipo": "ipotesi", "fonte": "prova"})
    assert piano.valida(d) == []
    v = piano.valori(d)
    extra = 40_000 * (1 - .45 - ip["materie_pct"]["v"][2] - ip["servizi_var_pct"]["v"][2]) if isinstance(ip["materie_pct"]["v"], list) else None
    if extra is not None:
        assert abs(v["ebitda"][3] - senza - extra) < 0.01
    ip["ricavi"][1]["volume"] = [0] * 5
    assert abs(piano.valori(d)["ebitda"][3] - senza) < 0.01
    ip["ires"]["v"] = 0; ip["ricavi"][1]["volume"] = [1000] * 5
    f = (b := piano.valori(d))["bep"][3] / b["ricavi"][3]
    for r in ip["ricavi"]:
        r["volume"] = [y * f for y in r["volume"]]
    assert abs(piano.valori(d)["utile"][3]) < 0.01


def test_capacita_e_iva_indetraibile():
    d = startup()
    r = d["ipotesi"]["ricavi"][0]; r.pop("volume"); r.update(capacita=[3000] * 5, saturazione=[.4, .6, .7, .8, .8])
    x = d["ipotesi"]["investimenti"][0]; x.update(iva=0, iva_indetraibile=.22)
    d["azienda"]["forma"] = "srl"
    assert piano.valida(d) == []
    v = piano.valori(d)
    assert v["ricavi"][2] == 50 * 1800 and v["ricavi_max"][1] == 150_000
    assert abs(v["capex"][1] - sum(y["v"][0] * (1 + y.get("iva_indetraibile", 0)) for y in d["ipotesi"]["investimenti"])) < 0.01
    assert any("ricavi massimi" in t for _, t in piano.allarmi(d, v, [str(2026 + i) for i in range(6)]))
    r["capacita"] = {"persone": 2, "al giorno": 7.5, "giorni": [200] * 5}
    amm = v["amm"][1]
    d["ipotesi"]["investimenti"].append({"nome": "Cauzione", "v": [4500, 0, 0, 0, 0], "vita": 0, "iva": 0, "tipo": "dato", "fonte": "contratto"})
    assert piano.valida(d) == []
    w = piano.valori(d)
    assert w["ricavi"][2] == v["ricavi"][2] and w["amm"][1] == amm and max(abs(y) for y in w["sbilancio"]) < 0.01


def test_conti_a_mano_2026():
    """Primo anno rifatto fuori dal motore."""
    v = piano.valori(carica())
    ric = 1_000_000 * 1.03 + 240_000 * 1.05
    ebitda = ric + 8000 - ric * .345 - (ric * .13 + 125_000 * 1.02) - 48_000 - 15_000 - (6 * 38_000 + 2 * 42_000) * 1.02
    amm = 44_000 + 260_000 / 8
    m = mutuo_a_mano(220_000, .052, 72, 6)
    inter = .045 * (190_000 + 142_000) / 2 + m[1][1] + 40_000 * .065
    ebt = ebitda - amm - inter
    imposte = (ebt + 6000) * .24 + (ebitda - amm + 60_000 - 8000) * .0482
    for k, atteso in (("ricavi", ric), ("ebitda", ebitda), ("oneri_fin", inter), ("utile", ebt - imposte)):
        assert abs(v[k][1] - atteso) < 0.01, (k, v[k][1], atteso)
    assert abs(v["rimborsi"][2] - (48_000 + m[2][0])) < 0.01


def test_mutuo_si_estingue():
    d = carica()
    d["orizzonte"] = 10
    ip = d["ipotesi"]
    for g in [x for x in ip.values() if isinstance(x, dict)] + ip["ricavi"] + ip["personale"] + ip["investimenti"] + ip["finanziamenti"]:
        for k, x in g.items():
            if isinstance(x, list):
                g[k] = x + [x[-1]] * 5
    ip["finanziamenti"][0]["quote"][5:] = [0] * 5
    assert piano.valida(d) == []
    v = piano.valori(d)
    assert abs(sum(v["rimborsi"][1:]) - 190_000 - 220_000) < 0.01
    assert v["sp_mloltre"][-1] < 0.01 and max(abs(x) for x in v["sbilancio"]) < 0.01


def startup():
    d = carica()
    for k in ("base", "storico"):
        d.pop(k)
    ip = d["ipotesi"]
    ip["finanziamenti"] = ip["finanziamenti"][1:]
    ip["ricavi"] = [{"nome": "Vendite", "prezzo": [50] * 5, "volume": [4000, 9000, 14000, 16000, 17000], "tipo": "ipotesi", "fonte": "prova"}]
    ip["aumenti_capitale"]["v"] = [100_000, 0, 0, 0, 0]
    ip["fidi"]["v"] = 0
    ip.pop("iva_recupero"); ip["iva_correnti"] = {"vendite": .10, "materie": .10, "servizi": .22, "affitti": .22, "tipo": "ipotesi", "fonte": "prova"}
    d["avvio"] = "2026-01"
    return d


def test_iva_e_mese_di_apertura():
    """Trovati sul piano di una pizzeria: IVA recuperata troppo presto e apertura impossibile."""
    d = startup(); ip = d["ipotesi"]
    v = piano.valori(d)
    netta = v["ricavi"][1] * .1 - (v["materie"][1] + v["rimanenze"][1] - v["rimanenze"][0]) * .1 - (v["servizi"][1] + v["godimento"][1]) * .22
    assert abs(v["iva_cred"][1] - max(v["iva_inv"][1] - netta, 0)) < 0.01 and v["iva_cred"][1] > 0
    assert max(abs(x) for x in v["sbilancio"]) < 0.01
    ip["iva_recupero"] = {"v": 1, "tipo": "ipotesi", "fonte": "prova"}
    assert any("iva_recupero" in x for x in piano.valida(d))
    ip.pop("iva_correnti")
    assert any("iva_correnti" in x for x in piano.valida(d))
    d = startup(); r = d["ipotesi"]["ricavi"][0]; r.pop("volume"); r.update(capacita={"posti": 60, "giorni": [310] * 5}, saturazione=[.5] * 5)
    assert piano.valida(d) == []
    d["avvio"] = "2026-07"
    assert any("ridurre i giorni" in x for x in piano.valida(d))
    r["capacita"]["giorni"] = [155, 310, 310, 310, 310]
    assert piano.valida(d) == []
    d.pop("avvio")
    assert any(x.startswith("avvio") for x in piano.valida(d))


def test_startup():
    d = startup()
    assert piano.valida(d) == []
    v = piano.valori(d)
    assert max(abs(x) for x in v["sbilancio"]) < 0.01 and v["ricavi"][1] == 200_000
    assert v["sp_mlentro"][0] == v["sp_mloltre"][0] == 0  # il mutuo del primo anno non esiste ancora nell'anno base


def test_iva_investimenti_fuori_dal_dscr():
    d = carica(); con = piano.valori(d)
    d["ipotesi"]["investimenti"][0]["iva"] = 0
    senza = piano.valori(d)
    assert abs(senza["cassa"][1] - con["cassa"][1] - 260_000 * .22 * .25) < 0.01  # 75% recuperato nell'anno
    assert con["cassa"][2] == senza["cassa"][2] or abs(con["cassa"][2] - senza["cassa"][2]) < 0.01
    assert con["dscr"] == senza["dscr"] and max(abs(x) for x in con["sbilancio"]) < 0.01


def test_allarme_capitale_minimo():
    """PN positivo ma sotto 10.000 per perdite: e' gia' 2482-ter, non 2482-bis."""
    d = carica(); v = piano.valori(d); et = [str(i) for i in range(6)]
    v["capitale"], v["pn"] = [50_000] * 6, [60_000, 2_539, 20_000, 40_000, 60_000, -5]
    d["azienda"]["forma"] = "S.r.l."
    a = {x[1][0]: x for x in piano.allarmi(d, v, et) if "patrimonio" in x[1] or "perdite" in x[1]}
    assert a["1"][0] == "BLOCCANTE" and "2482-ter" in a["1"][1] and a["2"][0] == "ATTENZIONE" and "3" not in a and "4" not in a
    d["azienda"]["forma"] = "SNC"
    assert not any("c.c." in x[1] for x in piano.allarmi(d, v, et))


def test_resistenza_separa_cassa_e_dscr():
    d = carica()
    c, s = (piano.limite(d, "ricavi", -.6, f) for f in (piano.cassa_ok, piano.dscr_ok))
    assert c < s < 0  # la cassa tiene piu' a lungo del DSCR
    d["ipotesi"]["finanziamenti"][1]["durata"] = 2  # rate pesanti: DSCR sotto 1 gia' nel caso base
    d["ipotesi"]["aumenti_capitale"]["v"] = [200_000, 0, 0, 0, 0]
    assert piano.limite(d, "ricavi", -.6, piano.dscr_ok) is None and piano.limite(d, "ricavi", -.6, piano.cassa_ok) is not None


def test_termini_processuali():
    import termini as T
    D = lambda s: T.data(s)
    for n, schema, ade, atteso in (("10/07/2026", "non-dovuto", None, "09/10/2026"), ("10/07/2026", "non-dovuto", "20/07/2026", "07/01/2027"),
                                   ("10/07/2026", "ricevuto", "20/07/2026", "09/11/2026"), ("03/12/2026", "omesso", None, "01/02/2027"),
                                   ("09/12/2026", "ricevuto", "26/12/2026", "08/02/2027"),  # istanza oltre i 15 giorni: niente sospensione
                                   ("10/08/2026", "non-dovuto", None, "30/10/2026"),         # notifica in agosto: si parte dal 1/9
                                   ("03/12/2026", "omesso", "10/12/2026", "01/02/2027")):
        assert T.ricorso(D(n), schema, ade and D(ade))[0] == D(atteso), (n, schema, ade)
    assert T.bonario(D("10/07/2026")) == D("13/10/2026")
    assert T.festivo(D("29/03/2027")) and T.festivo(D("05/04/2027")) is False  # Pasquetta 2027


def test_segnaposto_e_confronto():
    from documento import risolvi
    p = lambda x: {"tabelle": {}, "valori": {"cassa": {"2027": x}}, "formati": {}, "voci": {"cassa": "Cassa"}}
    t, e = risolvi("{{v:cassa:2027}} {{senza/v:cassa:2027}} {{confronto:cassa}} {{v:boh:2027}}", {"": p(10), "senza": p(-5)}, {})
    assert t.startswith("10 -5 | Cassa | 2027 |") and "| Piano proposto | 10 |" in t and "| senza | -5 |" in t and len(e) == 1


def test_rifiuta_ipotesi_senza_fonte():
    d = carica()
    d["ipotesi"]["dso"]["fonte"] = ""
    d["ipotesi"]["materie_pct"].pop("tipo")
    del d["ipotesi"]["ires"]
    e = "\n".join(piano.valida(d))
    assert "dso: 'fonte'" in e and "materie_pct: 'tipo'" in e and "ires: ipotesi mancante" in e


def test_bilancio_sbagliato_bloccato():
    st = leggi_json(ES / "storico.json")
    assert controlla(st["anni"]) == []
    x = copy.deepcopy(st["anni"])
    x["2025"]["servizi"] += 9000  # una cifra letta male dal PDF
    assert controlla(x)


def excel():
    import openpyxl
    from foglio import scrivi_json
    nuova = startup(); ip = nuova["ipotesi"]
    ip["ricavi"][0].pop("volume"); ip["ricavi"][0].update(capacita={"addetti": 5, "pezzi al giorno": [18] * 5, "giorni": 200}, saturazione=[.2, .5, .8, .85, .9])
    ip["investimenti"][0].update(iva=0, iva_indetraibile=.22); ip["finanziamenti"][0].update(mese=3, preammortamento_mesi=12)
    ip["personale"][1]["dipendente"] = False
    ip["ricavi"].append({"nome": "Collaboratori", "prezzo": [40] * 5, "volume": [0, 900, 1000, 1000, 1000], "costo_var_pct": .45, "tipo": "ipotesi", "fonte": "prova"})
    ip["investimenti"].append({"nome": "Cauzione", "v": [4500, 0, 0, 0, 0], "vita": 0, "iva": 0, "tipo": "dato", "fonte": "contratto"})
    for nome, d in (("azienda esistente", carica()), ("nuova impresa", nuova)):
      with tempfile.TemporaryDirectory() as tmp:
        for s in (1, 2, 3):
            W, *_ = piano.calcola(d, Path(tmp) / f"py_{s}.xlsx", s)
            W.chiudi()
        # scenario 1: il file vero, compresi Sintesi, Scenari e Controlli
        d.pop("storico", None); scrivi_json(Path(tmp) / "p.json", d)
        with contextlib.redirect_stdout(io.StringIO()):
            piano.esegui(Path(tmp) / "p.json", tmp); piano.esegui(Path(tmp) / "p.json", tmp, Path(tmp) / "risultati.json")
        (Path(tmp) / "business-plan.xlsx").replace(Path(tmp) / "py_1.xlsx")
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(RADICE / "tests/excel_ricalcolo.ps1"),
                        str(Path(tmp) / "py_1.xlsx"), tmp], check=True, timeout=90)
        tot = 0
        for s in (1, 2, 3):
            a = openpyxl.load_workbook(Path(tmp) / f"py_{s}.xlsx", data_only=True)
            b = openpyxl.load_workbook(Path(tmp) / f"excel_{s}.xlsx", data_only=True)
            for ws in a:
                for riga in ws.iter_rows():
                    for c in riga:
                        z = b[ws.title][c.coordinate].value
                        assert not str(z).startswith("#"), (nome, s, ws.title, c.coordinate, z)
                        if isinstance(c.value, (int, float)):
                            tot += 1
                            assert isinstance(z, (int, float)) and abs(c.value - z) < 0.01, (s, ws.title, c.coordinate, c.value, z)
                        elif c.value == "n.d.":
                            assert z == "n.d.", (s, ws.title, c.coordinate, z)
            a.close(); b.close()
        print(f"ok excel, {nome}: {tot} celle identiche tra Excel e motore, 3 scenari")


if __name__ == "__main__":
    for nome, f in list(globals().items()):
        if nome.startswith("test_"):
            f(); print("ok", nome)
    if "--excel" in sys.argv:
        excel()
