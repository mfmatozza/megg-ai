"""Installa dist/megg.mcpb come su un computer pulito e fa un lavoro intero parlando MCP, come l'app di Claude.
Uso: python estensione/prova.py cartella_vuota [--rete]"""
import json
import os
import subprocess
import sys
import time
import zipfile
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
T = Path(sys.argv[1]).resolve()
rete = "--rete" in sys.argv
casa, ext = T / "casa", T / "ext"
casa.mkdir(parents=True)
zipfile.ZipFile(RADICE / "dist/megg.mcpb").extractall(ext)
env = {**os.environ, "UV_CACHE_DIR": str(T / "cache"), "UV_PYTHON_INSTALL_DIR": str(T / "python"), "UV_MANAGED_PYTHON": "1"}
env.pop("VIRTUAL_ENV", None); env.pop("SSL_CERT_FILE", None)
t = time.time()
subprocess.run(["uv", "sync", "--locked", "--quiet"], cwd=ext, env=env, check=True)
print(f"preparazione alla prima installazione: {time.time() - t:.0f} s")
t = time.time()
p = subprocess.Popen(["uv", "run", "--directory", str(ext), "server.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8",
                     env={**env, "HOME": str(casa), "USERPROFILE": str(casa)})
n = 0


def chiedi(metodo, **par):
    global n
    n += 1
    p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": n, "method": metodo, "params": par}) + "\n"); p.stdin.flush()
    return json.loads(p.stdout.readline())


def usa(nome, errore=False, **arg):
    r = chiedi("tools/call", name=nome, arguments=arg)["result"]
    testo = r["content"][0]["text"]
    assert r["isError"] is errore, (nome, arg, testo[:600])
    return testo


try:
    assert chiedi("initialize", protocolVersion="2025-06-18")["result"]["serverInfo"]["name"] == "megg"
    print(f"avvio: {time.time() - t:.1f} s")
    p.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
    assert len(chiedi("tools/list")["result"]["tools"]) == 6
    assert chiedi("resources/list")["error"]["code"] == -32601
    assert "Regole che non si derogano" in usa("megg_inizia")
    assert "2482" in usa("megg_guida", file="parametri", cerca="2482")
    L = "Pizzeria Più Buona"
    usa("megg_scrivi", percorso="piano.json", contenuto=(RADICE / "esempi/piano.json").read_text(encoding="utf-8"), cartella=L)
    usa("megg_scrivi", percorso="storico.json", contenuto=(RADICE / "esempi/storico.json").read_text(encoding="utf-8"), cartella=L)
    assert "Modello quadrato" in usa("megg_esegui", script="piano", argomenti=["calcola", "piano.json", "-o", "richiesta"], cartella=L)
    usa("megg_scrivi", percorso="relazione.md", contenuto=(RADICE / "esempi/relazione.md").read_text(encoding="utf-8"), cartella=L)
    usa("megg_esegui", script="documento", argomenti=["relazione.md", "--dati", "richiesta/risultati.json", "-o", "Relazione.docx"], cartella=L)
    assert "08/02/2027" in usa("megg_esegui", script="termini", argomenti=["ricorso", "09/12/2026", "--schema", "ricevuto"], cartella=L)
    assert (casa / "Documents/megg-risultati" / L / "Relazione.docx").exists()
    f = usa("megg_leggi", cartella=L)
    assert "Relazione.docx" in f and "business-plan.xlsx" in f and "grafico-sintesi.png" in f, f
    # fuori dalla cartella MEGG non si va
    for x in ("../../fuori.txt", str(T / "x.txt")):
        usa("megg_scrivi", errore=True, percorso=x, contenuto="no", cartella=L)
        usa("megg_esegui", errore=True, script="bilancio", argomenti=["modello", "-o", x], cartella=L)
    usa("megg_leggi", errore=True, percorso="x.md", cartella="../../..")
    usa("megg_esegui", errore=True, script="../server", argomenti=[], cartella=L)
    assert not (T / "x.txt").exists() and not (casa / "fuori.txt").exists()
    print("ok lavoro completo: Excel, Word, grafico, termini, percorsi bloccati")
    if rete:
        for a, atteso in ((["norma", "codice civile", "--art", "2086"], "imprenditore"), (["cassazione", "9008/2026"], "9008"), (["prassi", "holding iva", "--anno", "2026"], "")):
            r = usa("megg_esegui", script="fonti", argomenti=a, cartella=L)
            print("rete", a[0], "OK" if atteso in r and "[uscita" not in r else "NO: " + r[-300:])
finally:
    p.kill()
