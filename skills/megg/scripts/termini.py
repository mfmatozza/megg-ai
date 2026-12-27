"""Termini per impugnare: conta i giorni, salta agosto, somma l'adesione, sposta sabati e festivi.

  python termini.py ricorso 03/12/2026 --schema omesso
  python termini.py ricorso 10/07/2026 --schema ricevuto --adesione 20/07/2026
  python termini.py bonario 10/07/2026

--schema: ricevuto   l'atto e' stato preceduto dallo schema d'atto (art. 6-bis L. 212/2000)
          non-dovuto atto escluso dal contraddittorio (DM 24/4/2024 e altri casi)
          omesso     lo schema era dovuto e non c'e'
Norme: art. 21 D.Lgs. 546/1992 (dal 2027 art. 67 D.Lgs. 175/2024), L. 742/1969, art. 6 D.Lgs. 218/1997,
art. 7-quater cc. 17-18 DL 193/2016, art. 155 c.p.c. Rileggerle con fonti.py prima di usarle in un atto.
"""
import argparse
import datetime as dt

from foglio import console_utf8

G = dt.timedelta(1)
NOMI = ("lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica")


def data(s):
    try:
        return dt.datetime.strptime(s, "%d/%m/%Y").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"data non valida: {s!r} (formato gg/mm/aaaa)")


def it(d): return f"{NOMI[d.weekday()]} {d:%d/%m/%Y}"


def festivo(d):
    a = d.year % 19; b, c = divmod(d.year, 100)  # Pasqua, algoritmo gregoriano anonimo
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    l = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * l) // 451
    pasqua = dt.date(d.year, (h + l - 7 * m + 114) // 31, (h + l - 7 * m + 114) % 31 + 1)
    fisse = {(1, 1), (6, 1), (25, 4), (1, 5), (2, 6), (15, 8), (1, 11), (8, 12), (25, 12), (26, 12)}
    if d.year >= 2026:
        fisse.add((4, 10))  # San Francesco, L. 151/2025
    return d.weekday() >= 5 or (d.day, d.month) in fisse or d == pasqua + G


def scadenza(notifica, giorni, sospeso=lambda d: d.month == 8):
    """Il giorno di notifica non conta; i giorni sospesi si saltano; se cade di sabato o festivo slitta."""
    d = notifica
    while giorni:
        d += G
        giorni -= not sospeso(d)
    while festivo(d):
        d += G
    return d


def ricorso(notifica, schema, adesione=None):
    base = scadenza(notifica, 60)
    o = [f"Ricorso senza istanza di adesione: {it(base)}"]
    lim = scadenza(notifica, 15, lambda d: False) if schema == "ricevuto" else base
    o.append(f"Istanza di adesione dopo la notifica: entro {it(lim)}" + (" (15 giorni; non ammessa se già chiesta sullo schema)" if schema == "ricevuto" else ""))
    finale = base
    if adesione and not notifica <= adesione <= lim:
        o.append("ATTENZIONE: istanza fuori termine, non contare sulla sospensione.")
    elif adesione and schema == "omesso":
        o.append(f"ATTENZIONE: i 90 giorni sono previsti per gli atti a cui il contraddittorio non si applica. Qui era dovuto: la scadenza {it(scadenza(notifica, 150))} "
                 "è contestabile. Termine sicuro: quello senza adesione.")
    elif adesione:
        finale = scadenza(notifica, 60 + (30 if schema == "ricevuto" else 90))
        o.append(f"Ricorso con adesione presentata il {adesione:%d/%m/%Y}: {it(finale)}")
    p = finale - 7 * G
    while festivo(p):
        p -= G
    o.append(f"TERMINE DA USARE: {it(finale)}. Scadenza interna prudenziale: {it(p)}.")
    o.append("Costituzione in giudizio: 30 giorni dalla notifica del ricorso. Controllare la data di notifica sull'originale (PEC: ricevuta di consegna).")
    return finale, o


def main():
    console_utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    r = s.add_parser("ricorso"); r.add_argument("notifica", type=data); r.add_argument("--adesione", type=data)
    r.add_argument("--schema", choices=("ricevuto", "non-dovuto", "omesso"), required=True)
    b = s.add_parser("bonario"); b.add_argument("notifica", type=data)
    x = p.parse_args()
    if x.cmd == "ricorso":
        print("\n".join(ricorso(x.notifica, x.schema, x.adesione)[1]))
    else:
        print("Pagamento o chiarimenti (60 giorni, fermi dal 1/8 al 4/9):", it(bonario(x.notifica)))


def bonario(n): return scadenza(n, 60, lambda d: d.month == 8 or d.month == 9 and d.day <= 4)


if __name__ == "__main__":
    main()
