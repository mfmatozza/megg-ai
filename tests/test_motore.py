"""Controlli del motore. python tests/test_motore.py [--excel]   (--excel richiede Microsoft Excel su Windows)"""
import copy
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


def test_conti_a_mano_2026():
    """Primo anno rifatto fuori dal motore."""
    v = piano.valori(carica())
    ric = 1_000_000 * 1.03 + 240_000 * 1.05
    ebitda = ric + 8000 - ric * .345 - (ric * .13 + 125_000 * 1.02) - 48_000 - 15_000 - (6 * 38_000 + 2 * 42_000) * 1.02
    amm = 44_000 + 260_000 / 8
    q1 = 220_000 * .052 / (1.052 ** 6 - 1)
    # il nuovo mutuo e' erogato nell'anno 1, prima rata nell'anno 2
    inter = .045 * (190_000 + 142_000) / 2 + .052 * (220_000 + 220_000) / 2 + 40_000 * .065
    ebt = ebitda - amm - inter
    imposte = (ebt + 6000) * .24 + (ebitda - amm + 60_000) * .0482
    for k, atteso in (("ricavi", ric), ("ebitda", ebitda), ("oneri_fin", inter), ("utile", ebt - imposte)):
        assert abs(v[k][1] - atteso) < 0.01, (k, v[k][1], atteso)
    assert abs(v["rimborsi"][2] - (48_000 + q1)) < 0.01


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


def test_startup():
    d = carica()
    for k in ("base", "storico"):
        d.pop(k)
    ip = d["ipotesi"]
    ip["finanziamenti"] = ip["finanziamenti"][1:]
    ip["ricavi"] = [{"nome": "Vendite", "prezzo": [50] * 5, "volume": [4000, 9000, 14000, 16000, 17000], "tipo": "ipotesi", "fonte": "prova"}]
    ip["aumenti_capitale"]["v"] = [100_000, 0, 0, 0, 0]
    ip["fidi"]["v"] = 0
    assert piano.valida(d) == []
    v = piano.valori(d)
    assert max(abs(x) for x in v["sbilancio"]) < 0.01 and v["ricavi"][1] == 200_000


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
    d = carica()
    with tempfile.TemporaryDirectory() as tmp:
        for s in (1, 2, 3):
            W, *_ = piano.calcola(d, Path(tmp) / f"py_{s}.xlsx", s)
            W.chiudi()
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
                        if isinstance(c.value, (int, float)):
                            tot += 1
                            assert isinstance(z, (int, float)) and abs(c.value - z) < 0.01, (s, ws.title, c.coordinate, c.value, z)
                        elif c.value == "n.d.":
                            assert z == "n.d.", (s, ws.title, c.coordinate, z)
            a.close(); b.close()
        print(f"ok excel: {tot} celle identiche tra Excel e motore, 3 scenari")


if __name__ == "__main__":
    for nome, f in list(globals().items()):
        if nome.startswith("test_"):
            f(); print("ok", nome)
    if "--excel" in sys.argv:
        excel()
