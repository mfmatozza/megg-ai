"""Da markdown a Word su carta intestata dello studio.

  python documento.py relazione.md -o relazione.docx [--dati risultati.json [senza=altra/risultati.json ...]]
                      [--modello modello-studio.docx] [--senza-intestazione] [--definitivo]

I numeri non si riscrivono a mano: si richiamano dal motore.
  {{tabella:conto_economico}}      tabella intera (chiavi in risultati.json -> tabelle)
  {{v:ebitda:2027}}                valore formattato       {{v:dscr:2027}} -> 1,46x
  {{grafico-sintesi.png}}          immagine nella cartella dei dati
Con piu' file di dati: il primo e' quello di base, gli altri si chiamano per nome.
  {{senza/v:ebitda:2027}}  {{senza/tabella:indici}}  {{senza/grafico-sintesi.png}}
  {{confronto:cassa}}              una riga per ogni piano, stessa grandezza
Se il motore segnala un piano bloccante o basato su stime, ogni pagina porta BOZZA; --definitivo la toglie.
I segnaposto irrisolti bloccano la scrittura. Fonti e punti non verificati vengono elencati dopo: il file c'e' ma non e' pronto.
Avvisa se il testo e' troppo lungo; le pagine esatte si contano aprendo il documento.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from foglio import console_utf8, it, leggi_json, tabella_md

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def risolvi(md, piani, cartelle):
    err = []

    def f(m):
        nome, _, chiave = m.group(1).strip().rpartition("/")
        tipo, *resto = chiave.split(":")
        if tipo.endswith(".png") and nome in cartelle:
            return f"![]({(cartelle[nome] / tipo).resolve()})"
        if not piani:
            err.append(f"{m.group(0)}: manca --dati"); return m.group(0)
        if nome not in piani:
            err.append(f"{m.group(0)}: piano '{nome}' non passato in --dati"); return m.group(0)
        dati = piani[nome]
        if tipo == "confronto" and resto and resto[0] in dati["valori"]:
            k = resto[0]
            anni = [a for a in dati["valori"][k] if any(p["valori"].get(k, {}).get(a) is not None for p in piani.values())]
            return tabella_md([dati.get("voci", {}).get(k, {"pn": "Patrimonio netto", "capitale": "Capitale sociale", "dividendi": "Dividendi"}.get(k, k))] + anni, [(n or "Piano proposto", [p["valori"].get(k, {}).get(a) for a in anni], dati["formati"].get(k, "eur")) for n, p in piani.items()])
        if tipo == "tabella" and resto and resto[0] in dati["tabelle"]:
            return dati["tabelle"][resto[0]]
        if tipo == "v" and len(resto) == 2 and resto[1] in dati["valori"].get(resto[0], {}):
            return it(dati["valori"][resto[0]][resto[1]], dati["formati"].get(resto[0], "eur"))
        err.append(f"{m.group(0)}: chiave inesistente"); return m.group(0)
    return re.sub(r"\{\{(.+?)\}\}", f, md), err


def verifica(md):
    """Controlli di forma sulle fonti. Non sostituiscono la lettura della fonte."""
    a = []
    corpo, _, fonti = md.partition("\n## Fonti")
    voci = dict(re.findall(r"^\s*\[(\d+)\]\s*(.+)$", fonti, re.M))
    usate = set(re.findall(r"\[(\d+)\](?!\()", corpo))
    for n in sorted(usate - set(voci), key=int):
        a.append(f"[{n}] richiamata nel testo ma assente in '## Fonti'")
    for n in sorted(set(voci) - usate, key=int):
        a.append(f"[{n}] elencata tra le fonti ma mai richiamata")
    for n, t in voci.items():
        if "http" not in t and "documento cliente" not in t.lower():
            a.append(f"[{n}] senza link né indicazione 'documento cliente'")
        if not re.search(r"verificat[ao] il \d{1,2}/\d{1,2}/\d{4}|NON VERIFICATA", t):
            a.append(f"[{n}] senza 'verificata il gg/mm/aaaa' o 'NON VERIFICATA'")
    for r in corpo.splitlines():
        if re.search(r"\b(Cass\.|Cassazione|CGT|Corte di Giustizia|Corte cost\.|[Cc]ircolare|[Rr]isoluzione|[Ii]nterpello)\b.*\d", r) and not re.search(r"\[\d+\]", r):
            a.append("citazione senza fonte numerata: " + r.strip()[:110])
    for x in re.findall(r"NON VERIFICATA|DA VERIFICARE|DA COMPLETARE|\[___+\]", md):
        a.append("resta un segnaposto: " + x)
    return a


def campo(par, istr):
    for tipo, testo in (("begin", None), (None, istr), ("end", None)):
        r = par.add_run()
        if tipo:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tipo)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = testo
        r._r.append(e)
        r.font.size = Pt(8)


def ombra(cella, colore):
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:fill"), colore)
    cella._tc.get_or_add_tcPr().append(s)


def inline(par, testo, size=None, colore=None):
    for p in re.split(r"(\*\*.+?\*\*|(?<!\*)\*[^*\s][^*]*\*|\[[^\]]+\]\(https?://[^)\s]+\)|https?://[^\s)]+)", testo):
        if not p:
            continue
        link = re.fullmatch(r"\[([^\]]+)\]\((.+)\)", p)
        if link or p.startswith("http"):
            t, u = link.groups() if link else (p, p)
            rid = par.part.relate_to(u, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
            h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
            r = par.add_run(t); r.font.color.rgb = RGBColor(0, 0x5F, 0x8F); r.font.underline = True
            h.append(r._r); par._p.append(h)
        elif p.startswith("**"):
            r = par.add_run(p[2:-2]); r.bold = True
        elif p.startswith("*"):
            r = par.add_run(p[1:-1]); r.italic = True
        else:
            r = par.add_run(p)
        if size:
            r.font.size = Pt(size)
        if colore:
            r.font.color.rgb = colore


def tabella(doc, righe, colore):
    dati = [[c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in righe]
    allin = [c.strip().endswith(":") for c in dati[1]]
    dati = [dati[0]] + dati[2:]
    nc = len(dati[0])
    size = 9 if nc <= 5 else 8
    t = doc.add_table(rows=len(dati), cols=nc)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    larg = doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin
    if any(allin):  # tabella numerica: prima colonna larga
        prima = int(larg * (0.62 if nc == 2 else 0.5 if nc == 3 else 0.32)); w = [prima] + [int((larg - prima) / (nc - 1))] * (nc - 1)
    else:           # tabella di testo: larghezze in proporzione al contenuto
        peso = [min(max(max(len(r[i]) if i < len(r) else 0 for r in dati), 28), 110) for i in range(nc)]
        w = [int(larg * p / sum(peso)) for p in peso]
    t.autofit = False
    for i, r in enumerate(dati):
        tr = t.rows[i]._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); tr.append(cs)
        if i == 0:
            tr.append(OxmlElement("w:tblHeader"))
        forte = r[0].startswith("**")
        for j in range(nc):
            c = t.cell(i, j); c.width = w[j]
            p = c.paragraphs[0]
            p.paragraph_format.space_after = p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.line_spacing = 1
            p.paragraph_format.keep_with_next = i == 0 or (len(dati) <= 26 and i < len(dati) - 1)  # le tabelle corte restano intere
            testo = r[j] if j < len(r) else ""
            neg = re.fullmatch(r"-[\d.,]+[%x]?( gg)?", testo)
            if allin[j] if j < len(allin) else False:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if i == 0:
                inline(p, f"**{testo}**" if testo else "", size, RGBColor(255, 255, 255)); ombra(c, colore)
            else:
                inline(p, f"**{testo.replace('**', '')}**" if forte and j and testo else testo, size, RGBColor(0xB0, 0x2A, 0x1E) if neg else None)
                if forte:
                    ombra(c, "EEF1F6")
            b = OxmlElement("w:tcBorders"); e = OxmlElement("w:bottom")
            for k, v in (("val", "single"), ("sz", "4"), ("color", "D5DAE6")):
                e.set(qn("w:" + k), v)
            b.append(e); c._tc.get_or_add_tcPr().append(b)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def crea(md, out, cartella_img, modello=None, intestazione=True, bozza=False):
    st = leggi_json(ASSETS / "studio.json")
    navy = RGBColor.from_string(st["colore"])
    doc = Document(str(modello)) if modello else Document()
    if modello:  # si tengono stili, intestazione e piede dello studio, si svuota il corpo
        for e in list(doc.element.body):
            if not e.tag.endswith("sectPr"):
                doc.element.body.remove(e)
    else:
        s = doc.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin = s.right_margin = Cm(2.2); s.top_margin, s.bottom_margin = Cm(3.2 if intestazione else 2.2), Cm(2.2)
        n = doc.styles["Normal"]; n.font.name = "Calibri"; n.font.size = Pt(10.5)
        n.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        n.paragraph_format.space_after = Pt(6); n.paragraph_format.line_spacing = 1.12
        for nome, sz, sp in (("Title", 24, 4), ("Heading 1", 16, 16), ("Heading 2", 13, 12), ("Heading 3", 11, 8)):
            h = doc.styles[nome]; h.font.name = "Calibri"; h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = navy
            rf = h.element.get_or_add_rPr().get_or_add_rFonts()
            for k in list(rf.attrib):
                if "heme" in k:
                    del rf.attrib[k]
            rf.set(qn("w:ascii"), "Calibri"); rf.set(qn("w:hAnsi"), "Calibri")
            h.paragraph_format.space_before = Pt(sp); h.paragraph_format.space_after = Pt(5); h.paragraph_format.keep_with_next = True
        bdr = doc.styles["Title"].element.pPr.find(qn("w:pBdr"))
        if bdr is not None:
            doc.styles["Title"].element.pPr.remove(bdr)
        if intestazione:
            p = s.header.paragraphs[0]
            if (ASSETS / st["logo"]).exists():
                p.add_run().add_picture(str(ASSETS / st["logo"]), height=Cm(1.5))
            p.add_run("   " + st["riga1"]).font.size = Pt(8)
            f = s.footer.paragraphs[0]; f.alignment = WD_ALIGN_PARAGRAPH.CENTER
            f.add_run(st["piede"] + " · pag. ").font.size = Pt(8)
            campo(f, "PAGE")
    if bozza:
        r = doc.sections[0].header.add_paragraph().add_run("BOZZA – dati da confermare")
        r.bold = True; r.font.size = Pt(9); r.font.color.rgb = RGBColor(0xB0, 0x2A, 0x1E)
    righe, i, primo_h1 = md.splitlines(), 0, True
    while i < len(righe):
        r = righe[i].rstrip()
        if r.startswith("|") and i + 1 < len(righe) and re.match(r"^\|[\s:|-]+\|?$", righe[i + 1].strip()):
            j = i
            while j < len(righe) and righe[j].strip().startswith("|"):
                j += 1
            tabella(doc, righe[i:j], st["colore"]); i = j; continue
        m = re.match(r"^(#{1,4})\s+(.*)", r)
        img = re.match(r"^!\[.*?\]\((.+?)\)$", r)
        if m:
            liv = len(m.group(1))
            if liv == 1 and primo_h1:
                doc.add_paragraph(m.group(2), style="Title"); primo_h1 = False
            else:
                doc.add_heading(m.group(2), max(1, liv - 1))
        elif img:
            f = (Path(cartella_img) / img.group(1)).resolve()
            if f.exists():
                doc.add_picture(str(f), width=doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin)
            else:
                print(f"ATTENZIONE: immagine non trovata, saltata: {f}")
        elif r.strip() == "---pagina---":
            doc.add_page_break()
        elif re.match(r"^\s*[-*]\s+", r):
            inline(doc.add_paragraph(style="List Bullet 2" if r.startswith("  ") else "List Bullet"), re.sub(r"^\s*[-*]\s+", "", r))
        elif re.match(r"^\s*\d+[.)]\s+", r):
            # numero scritto nel testo: la numerazione automatica di Word non riparte tra elenchi diversi
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.first_line_indent = Cm(-0.6)
            inline(p, r.strip())
        elif r.startswith(">"):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.6)
            inline(p, r.lstrip("> "), colore=RGBColor(0x5B, 0x67, 0x85))
        elif r.strip() and not re.fullmatch(r"-{3,}", r.strip()):
            inline(doc.add_paragraph(), r)
        i += 1
    doc.core_properties.author = st["nome"]
    doc.core_properties.comments = f"Bozza generata il {datetime.date.today():%d/%m/%Y}, da rivedere e firmare a cura del professionista"
    doc.save(str(out))


def main():
    console_utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("md"); p.add_argument("-o", required=True); p.add_argument("--dati", nargs="+", default=[]); p.add_argument("--modello")
    p.add_argument("--senza-intestazione", action="store_true"); p.add_argument("--definitivo", action="store_true")
    x = p.parse_args()
    percorsi = {("" if i == 0 else nome or f"piano{i + 1}"): Path(f) for i, (nome, _, f) in enumerate(d.rpartition("=") for d in x.dati)}
    piani = {k: leggi_json(f) for k, f in percorsi.items()}
    cartelle = {k: f.parent for k, f in percorsi.items()} or {"": Path(x.md).parent}
    bozza = not x.definitivo and any(a[0] in ("BLOCCANTE", "QUALITÀ DATI") for a in piani.get("", {}).get("allarmi", []))
    md, err = risolvi(Path(x.md).read_text(encoding="utf-8-sig"), piani, cartelle)
    if err:
        sys.exit("Segnaposto non risolti, documento non scritto:\n  " + "\n  ".join(err))
    crea(md, x.o, Path(x.md).parent, x.modello, not x.senza_intestazione, bozza)
    print("Scritto", x.o, "con dicitura BOZZA in ogni pagina (toglierla con --definitivo dopo la validazione)" if bozza else "")
    a = verifica(md)
    parole = len(re.sub(r"\{\{.*?\}\}|https?://\S+|[|*#]", " ", md.partition("\n## Fonti")[0]).split())
    if parole > 2000:
        a.append(f"testo di {parole} parole più le tabelle: oltre 8 pagine circa. Chi decide ne legge due: tagliare o spostare i dettagli nell'Excel")
    print("DA SISTEMARE PRIMA DELLA CONSEGNA:\n  - " + "\n  - ".join(a) if a else "Fonti: formato completo.")


if __name__ == "__main__":
    main()
