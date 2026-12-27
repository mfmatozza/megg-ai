"""MEGG come estensione dell'app di Claude: espone guida, riferimenti e script. Solo stdlib, MCP su stdio."""
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

QUI = Path(__file__).resolve().parent
SKILL = QUI / "megg"
VERSIONE = json.loads((QUI / "manifest.json").read_text(encoding="utf-8"))["version"]
SCRIPT = ("piano", "bilancio", "tesoreria", "valuta", "documento", "fonti", "termini", "benchmark")
TESTO = (".json", ".md", ".txt", ".csv", ".xbrl", ".xml")
MAX = 60_000
SITO = "https://github.com/mfmatozza/megg-ai/releases/latest"

AVVISO = """# Come si lavora da questa estensione
Gli script girano sul computer dell'utente, con la sua connessione. Al posto dei comandi della guida usa gli strumenti:
- `python scripts/X.py a b` -> `megg_esegui(script="X", argomenti=["a", "b"], cartella="nome-lavoro")`
- leggere o cercare in `references/Y.md` -> `megg_guida(file="Y", cerca="parola")`: usa `cerca` ogni volta che basta un punto
- scrivere `piano.json` o `relazione.md` -> `megg_scrivi`; rileggerli -> `megg_leggi`
Un lavoro = una cartella, sempre la stessa, col nome del cliente o del progetto. I percorsi sono relativi a quella cartella.
NON usare l'ambiente di esecuzione codice della chat per questi file: non vede la cartella e non raggiunge Normattiva.
File dell'utente (XBRL, CSV): se non sono allegati in chat, chiedi di trascinarli nella cartella e aprila con `megg_apri`.
Alla fine chiama sempre `megg_apri` e di' in una riga quali file aprire. Chi usa MEGG non è pratico di computer: niente termini tecnici, niente comandi, un passo alla volta.
"""


def radice():
    for p in (Path.home() / "Documents" / "megg-risultati", Path.home() / "megg-risultati"):
        try:
            p.mkdir(parents=True, exist_ok=True)
            (p / ".prova").write_text("ok"); (p / ".prova").unlink()
            return p
        except OSError:  # macOS: accesso a Documenti negato
            continue
    raise ValueError("non riesco a creare la cartella megg-risultati: controllare i permessi del disco")


def dentro(cartella, percorso="."):
    """Unico punto da cui passano i percorsi: mai fuori dalla cartella megg-risultati."""
    base = radice().resolve()
    p = (base / (cartella or "lavoro") / percorso).resolve()
    if p != base and base not in p.parents:
        raise ValueError(f"percorso fuori dalla cartella megg-risultati: {percorso}")
    return p


def taglia(t):
    return t if len(t) <= MAX else t[:MAX] + f"\n[...tagliato: {len(t)} caratteri in tutto, usa 'cerca' o un articolo preciso]"


def aggiornamento():
    try:
        u = "https://raw.githubusercontent.com/mfmatozza/megg-ai/main/.claude-plugin/plugin.json"
        nuova = json.loads(urllib.request.urlopen(u, timeout=4).read())["version"]
        num = lambda v: [int(x) for x in v.split(".")]
        if num(nuova) > num(VERSIONE):
            return f"\nVERSIONE NUOVA: installata {VERSIONE}, disponibile {nuova}. Dillo in una riga all'utente: scaricare megg.mcpb da {SITO} e fare doppio clic.\n"
    except Exception:
        pass
    return ""


def inizia():
    return AVVISO + aggiornamento() + f"\nCartella dei lavori: {radice()}\n\n" + (SKILL / "SKILL.md").read_text(encoding="utf-8")


def guida(file, cerca=""):
    nome = Path(file).stem
    p = SKILL / "references" / f"{nome}.md"
    if not re.fullmatch(r"[a-z-]+", nome) or not p.exists():
        raise ValueError("file disponibili: " + ", ".join(sorted(x.stem for x in p.parent.glob("*.md"))))
    t = p.read_text(encoding="utf-8")
    if cerca:
        righe = [f"{i}: {r}" for i, r in enumerate(t.splitlines(), 1) if cerca.lower() in r.lower()]
        return taglia("\n".join(righe)) or f"'{cerca}' non trovato in {nome}"
    return taglia(t)


def esegui(script, argomenti=(), cartella="lavoro"):
    if script not in SCRIPT:
        raise ValueError("script disponibili: " + ", ".join(SCRIPT))
    argomenti = [str(a) for a in argomenti]
    for a in argomenti:
        for pezzo in (a, a.split("=", 1)[-1]):
            if ".." in Path(pezzo).parts or pezzo.startswith("~") or os.path.isabs(pezzo) or re.match(r"[A-Za-z]:|/|\\", pezzo):
                raise ValueError(f"usa percorsi relativi alla cartella del lavoro: {a}")
    dove = dentro(cartella); dove.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "PYTHONUTF8": "1", "MPLBACKEND": "Agg", "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        import certifi
        env.setdefault("SSL_CERT_FILE", certifi.where())
    except ImportError:
        pass
    r = subprocess.run([sys.executable, str(SKILL / "scripts" / f"{script}.py"), *argomenti], cwd=dove, env=env, stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=170)
    esito = "" if r.returncode == 0 else f"\n[uscita {r.returncode}: il risultato non si usa così com'è]"
    return taglia((r.stdout + ("\n" + r.stderr if r.stderr.strip() else "")).strip()) + esito


def scrivi(percorso, contenuto, cartella="lavoro"):
    p = dentro(cartella, percorso)
    if p.suffix.lower() not in TESTO:
        raise ValueError("si scrivono solo file di testo: " + ", ".join(TESTO))
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(contenuto, encoding="utf-8")
    return f"Scritto {p}"


def leggi(percorso=".", cartella="lavoro"):
    p = dentro(cartella, percorso)
    if p.is_dir():
        return "\n".join(sorted(str(x.relative_to(p)) for x in p.rglob("*") if x.is_file())) or "cartella vuota"
    if p.suffix.lower() not in TESTO:
        raise ValueError("si leggono solo file di testo; PDF, Word ed Excel vanno allegati in chat")
    return taglia(p.read_text(encoding="utf-8", errors="replace"))


def apri(cartella="lavoro"):
    p = dentro(cartella)
    if not p.is_dir():
        raise ValueError("cartella inesistente")
    if sys.platform == "win32":
        os.startfile(p)
    else:
        subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(p)], check=False)
    return f"Aperta {p}"


S = lambda d: {"type": "string", "description": d}
CART = S("Nome della cartella del lavoro, sempre lo stesso per tutto il lavoro, es. 'Pizzeria Rossi'")
STRUMENTI = {
    "megg_inizia": (inizia, "Inizia un lavoro", "Chiamare SEMPRE per prima, prima di rispondere, quando la richiesta riguarda commercialisti, imprese o fisco italiano: business plan, "
                    "bilanci, indici, DSCR, tesoreria, valutazioni, perizie, pareri, norme, accertamenti, ricorsi, bandi, revisione, terzo settore, verbali. Restituisce metodo e regole.", {}, [], True),
    "megg_guida": (guida, "Consulta la guida", "Legge un file di riferimento (parametri fiscali, business-plan, contenzioso, bandi...). Con 'cerca' restituisce solo le righe utili.",
                   {"file": S("Nome senza estensione, es. 'parametri'"), "cerca": S("Parola o parte di parola")}, ["file"], True),
    "megg_esegui": (esegui, "Calcola, legge le norme, crea i file", "Esegue uno script di MEGG sul computer dell'utente: calcoli, Excel, Word, lettura di norme e sentenze da fonti ufficiali. Con argomenti ['-h'] mostra come si usa.",
                    {"script": {"type": "string", "enum": list(SCRIPT)}, "argomenti": {"type": "array", "items": {"type": "string"}, "description": "Argomenti come da guida, percorsi relativi"}, "cartella": CART}, ["script", "argomenti", "cartella"], False),
    "megg_scrivi": (scrivi, "Scrive un file di lavoro", "Scrive un file di testo (json, md, csv) nella cartella del lavoro.",
                    {"percorso": S("es. piano.json"), "contenuto": S("Testo completo"), "cartella": CART}, ["percorso", "contenuto", "cartella"], False),
    "megg_leggi": (leggi, "Legge un file di lavoro", "Legge un file di testo della cartella del lavoro; senza percorso elenca i file.",
                   {"percorso": S("es. piano.json"), "cartella": CART}, ["cartella"], True),
    "megg_apri": (apri, "Apre la cartella", "Apre la cartella del lavoro sullo schermo dell'utente. Da chiamare alla fine.", {"cartella": CART}, ["cartella"], True),
}


def rispondi(m):
    metodo, par = m.get("method"), m.get("params") or {}
    if metodo == "initialize":
        return {"protocolVersion": par.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "megg", "version": VERSIONE},
                "instructions": "Assistente di studio per commercialisti italiani. Per ogni richiesta professionale chiama prima megg_inizia e segui ciò che restituisce."}
    if metodo == "ping":
        return {}
    if metodo == "tools/list":
        return {"tools": [{"name": n, "title": tit, "description": d, "inputSchema": {"type": "object", "properties": pr, "required": ob},
                           "annotations": {"title": tit, "readOnlyHint": ro, "destructiveHint": False}} for n, (_, tit, d, pr, ob, ro) in STRUMENTI.items()]}
    if metodo == "tools/call":
        try:
            if par.get("name") not in STRUMENTI:
                raise ValueError(f"strumento sconosciuto: {par.get('name')}")
            t, errore = STRUMENTI[par["name"]][0](**(par.get("arguments") or {})), False
        except subprocess.TimeoutExpired:
            t, errore = "tempo scaduto (170 secondi): riprovare o dividere il lavoro", True
        except Exception as e:
            t, errore = f"{type(e).__name__}: {e}", True
        return {"content": [{"type": "text", "text": t}], "isError": errore}
    return None


def main():
    sys.stdin.reconfigure(encoding="utf-8"); sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    for riga in sys.stdin:
        try:
            m = json.loads(riga)
        except ValueError:
            continue
        if "id" not in m or "method" not in m:
            continue
        r = rispondi(m)
        out = {"jsonrpc": "2.0", "id": m["id"], **({"result": r} if r is not None else {"error": {"code": -32601, "message": f"metodo non gestito: {m['method']}"}})}
        print(json.dumps(out, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
