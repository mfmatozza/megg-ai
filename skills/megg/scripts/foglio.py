"""Celle che portano insieme valore e formula Excel.

Ogni riga dei modelli e' definita una volta sola: da li' escono sia il numero (Python)
sia la formula viva (Excel). Cosi' relazione, controlli e foglio non possono divergere.
"""
import json
import sys

import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell

NAVY, TEAL, GRIGIO = "#20335F", "#00797A", "#EEF1F6"


class C:
    """Cella: v = valore (None = non determinabile), f = espressione Excel senza '='."""
    __slots__ = ("v", "f", "foglio")

    def __init__(self, v, f=None, foglio=None):
        self.v = v
        self.f = repr(v) if f is None else f
        self.foglio = foglio

    def _op(self, o, s, fn, inv=False):
        o = o if isinstance(o, C) else C(o)
        a, b = (o, self) if inv else (self, o)
        v = None if a.v is None or b.v is None else fn(a.v, b.v)
        return C(v, f"({a.f}{s}{b.f})")

    def __add__(self, o): return self._op(o, "+", lambda a, b: a + b)
    def __radd__(self, o): return self if isinstance(o, int) and o == 0 else self._op(o, "+", lambda a, b: a + b, True)
    def __sub__(self, o): return self._op(o, "-", lambda a, b: a - b)
    def __rsub__(self, o): return self._op(o, "-", lambda a, b: a - b, True)
    def __mul__(self, o): return self._op(o, "*", lambda a, b: a * b)
    def __rmul__(self, o): return self._op(o, "*", lambda a, b: a * b, True)
    def __pow__(self, o): return self._op(o, "^", lambda a, b: a ** b)
    def __neg__(self): return 0 - self


def _c(x): return x if isinstance(x, C) else C(x)


def div(a, b):
    """Divisione che dichiara 'n.d.' invece di inventare un numero se il denominatore e' <= 0."""
    a, b = _c(a), _c(b)
    v = None if a.v is None or b.v is None or b.v <= 0 else a.v / b.v
    return C(v, f'IFERROR(IF({b.f}>0,{a.f}/{b.f},"n.d."),"n.d.")')  # IFERROR: a o b possono essere gia' "n.d."


def _multi(nome, fn, xs):
    xs = [_c(x) for x in xs]
    return C(fn(x.v for x in xs), f"{nome}({','.join(x.f for x in xs)})")


def massimo(*xs): return _multi("MAX", max, xs)
def minimo(*xs): return _multi("MIN", min, xs)


def scegli(idx, xs):
    xs = [_c(x) for x in xs]
    return C(xs[int(idx.v) - 1].v, f"CHOOSE({idx.f},{','.join(x.f for x in xs)})")


FORMATI = {
    "eur": "#,##0;[Red]-#,##0;-", "pct": "0.0%;[Red]-0.0%", "pct2": "0.00%;[Red]-0.00%", "x": '0.00"x";[Red]-0.00"x"',
    "gg": '0 "gg"', "num": "#,##0.00", "int": "0", "txt": "@",
}


class Cartella:
    def __init__(self, percorso, fogli):
        self.wb = xlsxwriter.Workbook(str(percorso)) if percorso else None
        self.fmt = {}
        self.fogli = {n: Foglio(self, n) for n in fogli}

    def f(self, **k):
        key = tuple(sorted(k.items()))
        if key not in self.fmt:
            self.fmt[key] = self.wb.add_format({"font_name": "Calibri", "font_size": 10, "valign": "vcenter", **k})
        return self.fmt[key]

    def __getitem__(self, n): return self.fogli[n]

    def chiudi(self):
        if self.wb:
            self.wb.close()


class Foglio:
    """col0 = prima colonna dei periodi (A = voce, B = nota/fonte)."""

    def __init__(self, cart, nome):
        self.c, self.nome, self.r, self.col0 = cart, nome, 0, 2
        self.ws = cart.wb.add_worksheet(nome) if cart.wb else None
        if self.ws:
            self.ws.hide_gridlines(2)
            self.ws.set_column(0, 0, 46)
            self.ws.set_column(1, 1, 30)
            self.ws.set_column(2, 14, 13)
            self.ws.set_landscape()
            self.ws.fit_to_pages(1, 0)
            self.ws.set_paper(9)

    def titolo(self, testo, sotto=""):
        if self.ws:
            self.ws.set_row(self.r, 24)
            self.ws.write(self.r, 0, testo, self.c.f(bold=True, font_size=15, font_color=NAVY))
            self.ws.write(self.r + 1, 0, sotto, self.c.f(font_color="#5B6785"))
        self.r += 3

    def testata(self, etichetta, colonne, nota=""):
        if self.ws:
            h = self.c.f(bold=True, bg_color=NAVY, font_color="white", align="right")
            hl = self.c.f(bold=True, bg_color=NAVY, font_color="white")
            self.ws.write(self.r, 0, etichetta, hl)
            self.ws.write(self.r, 1, nota, hl)
            for i, x in enumerate(colonne):
                self.ws.write(self.r, self.col0 + i, x, h)
        self.r += 1

    def testo(self, *celle, **stile):
        if self.ws:
            for i, x in enumerate(celle):
                self.ws.write(self.r, i, x, self.c.f(**stile))
        self.r += 1

    def salta(self, n=1): self.r += n

    def _ref(self, col): return f"'{self.nome}'!{xl_rowcol_to_cell(self.r, col, True, True)}"

    def _scrivi(self, col, x, stile, inp):
        if x is None:
            if self.ws:
                self.ws.write_blank(self.r, col, None, self.c.f(**stile))
            return C(None, "0")  # vuoto: se una formula lo usa per errore diventa n.d., non zero
        x = _c(x)
        ref = self._ref(col)
        if self.ws:
            if inp:
                stile = {**stile, "font_color": "#0000FF", "bg_color": "#FFFBE6"}
            fm = self.c.f(**stile)
            if inp or x.f == repr(x.v):
                if x.v is None:
                    self.ws.write(self.r, col, "n.d.", fm)
                else:
                    self.ws.write_number(self.r, col, x.v, fm)
            else:
                # i riferimenti allo stesso foglio restano corti e leggibili
                formula = "=" + x.f.replace(f"'{self.nome}'!", "")
                self.ws.write_formula(self.r, col, formula, fm, "n.d." if x.v is None else x.v)
        return C(x.v, ref, self.nome)

    def riga(self, voce, n, fn, formato="eur", nota="", forte=False, inp=False):
        """fn(t, riga_finora) -> C | numero | None (cella vuota). Restituisce le celle posizionate."""
        return self.blocco(n, [("r", voce, lambda t, R: fn(t, R["r"]), formato, nota, forte, inp)])["r"]

    def blocco(self, n, righe):
        """Righe che dipendono l'una dall'altra tra periodi diversi: si riempie colonna per colonna.
        righe = [(chiave, voce, fn(t, R), formato, nota, forte, inp)]; R[chiave] = celle gia' posizionate."""
        r0, R, stili = self.r, {x[0]: [] for x in righe}, []
        for i, (_, voce, _, formato, nota, forte, _) in enumerate(righe):
            stile = {"num_format": FORMATI[formato], "align": "right"}
            base = {"bg_color": GRIGIO, "top": 1} if forte else {}
            if self.ws:
                self.ws.write(r0 + i, 0, voce, self.c.f(**base, **({"bold": True} if forte else {})))
                self.ws.write(r0 + i, 1, nota, self.c.f(font_size=8, font_color="#5B6785", **base))
            stili.append({**stile, **base, **({"bold": True} if forte else {})})
        for t in range(n):
            for i, (k, _, fn, _, _, _, inp) in enumerate(righe):
                self.r = r0 + i
                R[k].append(self._scrivi(self.col0 + t, fn(t, R), stili[i], inp))
        self.r = r0 + len(righe)
        return R


def leggi_json(p):
    try:
        with open(p, encoding="utf-8-sig") as fh:
            return json.load(fh)
    except FileNotFoundError:
        sys.exit(f"File non trovato: {p}")
    except json.JSONDecodeError as e:
        sys.exit(f"{p}: JSON non valido, riga {e.lineno}: {e.msg}")


def scrivi_json(p, d):
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)


def console_utf8():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")


def it(x, formato="eur"):
    """Numero in formato italiano per testi e tabelle."""
    if x is None:
        return "n.d."
    if formato == "pct":
        s = f"{x * 100:,.1f}"
    elif formato == "pct2":  # aliquote e tassi: 4,82% non diventa 4,8%
        s = f"{x * 100:,.2f}".removesuffix("0").removesuffix(".0")
    elif formato in ("x", "num"):
        s = f"{x:,.2f}"
    else:
        s = f"{x:,.0f}"
    s = s.replace(",", "§").replace(".", ",").replace("§", ".")
    if s in ("-0", "-0,0", "-0,00"):
        s = s[1:]
    return s + {"pct": "%", "pct2": "%", "x": "x", "gg": " gg"}.get(formato, "")


def tabella_md(intestazione, righe):
    """righe = [(voce, [valori], formato)] -> tabella markdown."""
    o = ["| " + " | ".join(intestazione) + " |", "|---|" + "---:|" * (len(intestazione) - 1)]
    for voce, valori, formato in righe:
        o.append(f"| {voce} | " + " | ".join(it(v, formato) for v in valori) + " |")
    return "\n".join(o)
