# Benchmark di settore e ipotesi macro
Verificato il: 26/12/2026

**Quando si usa.** Solo per dati mancanti stimabili (`business-plan.md` §7.3). Il valore va nel piano con etichetta **[S] STIMATO**, fonte, anno, classe di addetti e intervallo. Lo storico del cliente vince sempre sul benchmark; se divergono, la differenza va spiegata, non corretta. **Unità nuova di un'impresa esistente** (secondo negozio, nuova linea): caso base = il più prudente tra storico del cliente e intervallo di settore per la stessa classe, con avviamento graduale; l'altro valore diventa uno scenario. Se l'esito cambia tra i due, dirlo in prima pagina.
**Mai** dai benchmark: debiti, saldi, contratti, requisiti di bando, autodichiarazioni, perizie come unico metodo.

## 1. Margini, personale, produttività per settore
**Fonte:** ISTAT, *Risultati economici delle imprese*, dataflow `161_267_DF_DCSP_SBSNAZ_3`, **anno 2024** (ultimo disponibile), Italia, estratto oggi dall'[API ISTAT](https://www.istat.it/classificazioni-e-strumenti/web-services-sdmx/). Controllo: fatturato e MOL 2024 confrontati con [Eurostat `sbs_ovw_act`](https://ec.europa.eu/eurostat/databrowser/view/sbs_ovw_act/default/table) (aggiornato il 30/9/2026) su 825 codici, nessuno scarto oltre lo 0,5%.

**Come si legge**
- Tutto in % del fatturato, salvo **F/add** = fatturato per addetto in migliaia di euro (gli addetti includono titolari e soci che lavorano).
- **MOL**: valore 2024 e, tra parentesi, minimo e massimo 2022–2024. È valore aggiunto meno costi del personale dipendente.
- **Rett.** = MOL rettificato, calcolo nostro: MOL − (addetti − dipendenti) × costo medio di un dipendente della stessa classe. Toglie il lavoro non pagato del titolare. **È la colonna da confrontare con una SRL che paga l'amministratore.**
- **M/S/G** = materie e merci / servizi / godimento beni di terzi (affitti, leasing operativi), classe 2–9. Non chiude a 100: mancano oneri diversi, altri ricavi, scorte.
- Codici **ATECO 2007**, non 2025 (§6).

| Settore | ATECO 2007 | MOL 2–9 add. | Rett. | Pers. | F/add | MOL 10–19 add. | Rett. | Pers. | F/add | M/S/G 2–9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Carni: lavorazione, salumi | 10.1 | 7,5 (6,2–7,5) | 3,5 | 9 | 230 | 5,4 (5,4–6,4) | 4,5 | 8 | 396 | 67 / 15 / 1 |
| Lattiero-caseario | 10.5 | 7,2 (4,6–7,3) | 3,2 | 9 | 201 | 6,8 (5,0–6,8) | 5,9 | 8 | 366 | 75 / 10 / 1 |
| Panificio, pasticceria artigiana | 10.71 | 15 (10–15) | −1 | 24 | 53 | 11 (7–11) | 6 | 31 | 70 | 44 / 12 / 5 |
| Vino | 11.02 | 10 (7–10) | 7 | 8 | 287 | 11 (10–11) | 10 | 8 | 464 | 66 / 14 / 2 |
| Abbigliamento | 14 | 12 (12–13) | 5 | 19 | 81 | 10 (10–11) | 8 | 23 | 95 | 41 / 22 / 5 |
| Legno, infissi in legno | 16.2 | 20 (17–20) | 9 | 15 | 113 | 15 (13–16) | 12 | 18 | 177 | 47 / 14 / 3 |
| Stampa | 18 | 19 (17–19) | 8 | 19 | 94 | 16 (16–16) | 13 | 23 | 139 | 35 / 20 / 7 |
| Carpenteria metallica | 25.11 | 18 (15–18) | 11 | 19 | 130 | 15 (13–15) | 13 | 22 | 168 | 40 / 19 / 4 |
| Infissi in metallo | 25.12 | 19 (16–19) | 10 | 16 | 114 | 16 (13–16) | 14 | 19 | 161 | 51 / 11 / 3 |
| Lavorazioni meccaniche conto terzi | 25.6 | 22 (21–23) | 13 | 24 | 108 | 18 (18–18) | 15 | 28 | 132 | 27 / 21 / 7 |
| Mobili | 31 | 18 (15–18) | 6 | 19 | 100 | 12 (11–12) | 10 | 21 | 151 | 41 / 18 / 4 |
| Edilizia: costruzione edifici | 41.2 | 16 (14–16) | 10 | 17 | 158 | 14 (13–15) | 12 | 19 | 203 | 33 / 32 / 3 |
| Impianti elettrici | 43.21 | 22 (18–22) | 12 | 19 | 110 | 17 (13–17) | 14 | 24 | 145 | 40 / 18 / 2 |
| Impianti idraulici, clima | 43.22 | 23 (20–23) | 12 | 17 | 109 | 16 (15–16) | 13 | 24 | 139 | 42 / 16 / 2 |
| Finiture edili | 43.3 | 23 (20–23) | 8 | 21 | 100 | 15 (15–17) | 12 | 27 | 136 | 33 / 21 / 3 |
| Autoriparazione | 45.2 | 17 (15–17) | 3 | 18 | 86 | 13 (11–13) | 10 | 21 | 144 | 49 / 12 / 4 |
| Ingrosso alimentari | 46.3 | 4,5 (4,2–4,5) | 2,7 | 4 | 484 | 4,7 (4,1–4,8) | 4,2 | 5 | 581 | 83 / 8 / 1 |
| Ingrosso beni di consumo | 46.4 | 7,6 (7,2–7,6) | 4,7 | 7 | 338 | 7,6 (7,5–7,9) | 6,9 | 8 | 483 | 71 / 13 / 2 |
| Minimarket, supermercati | 47.1 | 5,8 (4,6–5,8) | −0,7 | 9 | 139 | 3,9 (3,6–3,9) | 2,9 | 11 | 220 | 77 / 6 / 4 |
| Dettaglio alimentare specializzato | 47.2 | 15 (12–15) | 3 | 10 | 96 | 8,7 (3,9–8,7) | 6,4 | 16 | 135 | 64 / 7 / 3 |
| Ferramenta, materiali edili | 47.52 | 11 (11–11) | 3 | 8 | 176 | 8,9 (8,9–9,9) | 7,6 | 10 | 299 | 71 / 8 / 2 |
| Dettaglio abbigliamento | 47.71 | 8,0 (7,8–8,4) | −1,4 | 13 | 101 | 5,0 (5,0–5,8) | 3,5 | 16 | 149 | 64 / 8 / 8 |
| Farmacie | 47.73 | 16 (16–17) | 12 | 10 | 228 | 12 (12–14) | 11 | 13 | 229 | 67 / 5 / 2 |
| E-commerce | 47.91 | 5,8 (4,9–5,8) | 3,1 | 6 | 324 | 4,1 (3,4–5,6) | 3,7 | 7 | 477 | 64 / 24 / 2 |
| Trasporto merci su strada | 49.4 | 12 (11–12) | 4 | 21 | 131 | 8,3 (7,4–8,3) | 6,3 | 26 | 149 | 28 / 33 / 6 |
| Alberghi | 55.1 | 26 (23–26) | 17 | 21 | 86 | 24 (22–24) | 21 | 26 | 107 | 16 / 28 / 8 |
| B&B, case vacanza | 55.2 | 27 (27–28) | 13 | 19 | 70 | 19 (15–20) | 18 | 23 | 112 | 12 / 31 / 12 |
| Ristoranti | 56.1 | 12 (10–12) | 1 | 24 | 51 | 11 (9–11) | 7 | 30 | 63 | 44 / 13 / 7 |
| Bar | 56.3 | 13 (11–13) | −2 | 21 | 49 | 9,1 (7,7–9,1) | 5,5 | 29 | 64 | 47 / 11 / 8 |
| Software, consulenza IT | 62.0 | 19 (19–20) | 10 | 24 | 132 | 17 (15–17) | 15 | 34 | 133 | 20 / 37 / 3 |
| Locazione immobili propri | 68.2 | 56 (53–56) | 18 | 7 | 81 | 41 (38–41) | 40 | 13 | 295 | 8 / 25 / 9 |
| Agenzie e gestione immobiliare | 68.3 | 34 (32–34) | 18 | 19 | 75 | 18 (18–23) | 15 | 24 | 147 | 3 / 35 / 9 |
| Contabilità, consulenza fiscale | 69.2 | 38 (34–39) | 24 | 25 | 74 | 31 (27–31) | 25 | 30 | 99 | 1 / 25 / 7 |
| Consulenza aziendale | 70.2 | 19 (18–19) | 11 | 21 | 165 | 12 (11–12) | 10 | 28 | 190 | 10 / 48 / 5 |
| Architettura, ingegneria | 71.1 | 40 (38–41) | 27 | 13 | 132 | 19 (16–20) | 18 | 20 | 222 | 4 / 40 / 3 |
| Pubblicità | 73.1 | 15 (14–15) | 9 | 14 | 176 | 12 (11–12) | 10 | 20 | 207 | 17 / 48 / 6 |
| Agenzie di viaggio | 79.1 | 7,1 (6,9–7,1) | 3,9 | 6 | 312 | 5,5 (5,5–7,3) | 5,0 | 7 | 485 | 35 / 50 / 2 |
| Pulizie | 81.2 | 25 (24–25) | 14 | 31 | 44 | 13 (13–15) | 10 | 44 | 43 | 12 / 29 / 3 |
| Cura del verde | 81.3 | 26 (23–26) | 8 | 29 | 57 | 16 (13–16) | 14 | 32 | 88 | 22 / 18 / 5 |
| Formazione, corsi | 85.5 | 21 (20–21) | 10 | 22 | 77 | 14 (14–15) | 9 | 28 | 96 | 6 / 46 / 7 |
| Studi odontoiatrici | 86.23 | 15 (15–26) | 8 | 17 | 90 | 12 (12–17) | 10 | 19 | 140 | 10 / 37 / 6 |
| Altra sanità (fisioterapia, laboratori) | 86.9 | 20 (20–23) | 12 | 20 | 87 | 17 (17–18) | 15 | 24 | 115 | 10 / 40 / 7 |
| Residenze anziani e disabili | 87.3 | 9,4 (7,1–9,4) | 5,4 | 24 | 64 | 6,9 (4,5–6,9) | 5,3 | 39 | 54 | 9 / 47 / 9 |
| Asili nido | 88.91 | 21 (21–22) | 9 | 46 | 29 | 10 (9–11) | 7 | 62 | 29 | 8 / 17 / 10 |
| Palestre | 93.13 | 17 (14–19) | 8 | 17 | 81 | 17 (6–17) | 16 | 21 | 109 | 5 / 45 / 19 |
| Riparazione beni personali e casa | 95.2 | 21 (20–21) | 1 | 19 | 62 | 15 (12–15) | 11 | 29 | 90 | 42 / 14 / 4 |
| Lavanderie | 96.01 | 26 (20–26) | 5 | 25 | 37 | 21 (13–21) | 17 | 32 | 70 | 14 / 25 / 10 |
| Parrucchieri, estetica | 96.02 | 24 (23–24) | 0 | 35 | 27 | 10 (10–10) | 5 | 49 | 36 | 19 / 13 / 8 |

**Agricoltura:** ISTAT ed Eurostat SBS [non la coprono](https://ec.europa.eu/eurostat/cache/metadata/en/sbs_esms.htm). Dato di branca, non d'impresa: [Eurostat `aact_eaa01`](https://ec.europa.eu/eurostat/databrowser/view/aact_eaa01/default/table) e `aact_ali01`, Italia **2025**: su 74,3 mld di produzione, consumi intermedi 42%, redditi da lavoro dipendente 13%, reddito misto 38% (2024: 36%; include i contributi alla produzione, pari all'8%), produzione per unità di lavoro 69.000 euro. Per la singola azienda servono i dati RICA del CREA: la serie RICA su ISTAT si ferma al **2015**, non usarla.

**Letture da non sbagliare**
- **Bar, ristoranti, panifici, minimarket, negozi di abbigliamento con 2–9 addetti:** rettificato intorno a zero o negativo. Il MOL medio paga il lavoro del titolare e nulla più. Un piano con EBITDA 15% *dopo* il compenso del titolare è fuori scala e va dimostrato.
- **Edilizia e impianti:** 2022–2024 comprende gli anni dei bonus edilizi (valutazione nostra); per il 2027–2029 usare la parte bassa dell'intervallo.
- **Studi odontoiatrici:** MOL 2–9 da 26% (2023) a 15% (2024): rottura forte, motivo non accertato. Non usare un solo anno.
- **Palestre 10–19:** 66 imprese in Italia; intervallo 6–17%. Campione troppo piccolo per una media.
- **Locazione immobiliare:** MOL alto perché il costo è in ammortamenti e interessi. Guardare DSCR, non MOL.

## 2. Tempi di incasso e pagamento
| Dato | Valore | Periodo e fonte |
|---|---|---|
| Giorni medi di pagamento, micro | **50** (52 nel 2023) | 2025, Cerved via [Teleborsa](https://www.teleborsa.it/News/2026/04/13/cerved-calano-i-tempi-di-pagamento-delle-imprese-51.html), secondaria |
| Piccole / medie / grandi | **57 / 63 / 73** | c.s. |
| Di cui ritardo: Centro / Sud e Isole / Nord Est | 10,7 / 13,6 / 6,3 giorni | c.s. |
| Ritardo nel Lazio | 13,8 giorni; 14,3 nel 4° trimestre | c.s. |
| Ritardo per settore: agricoltura / trasporti / distribuzione | 14,0 / 10,3 / 8,3 giorni | c.s. |
| Costruzioni | 10,3 giorni di ritardo | 4° trim. 2025, c.s. |
| Imprese che pagano alla scadenza | **42,0%**; Centro 37,5%; grandi 21,1% | 2° trim. 2026, Cribis via [Teleborsa](https://www.teleborsa.it/News/2026/07/10/studio-pagamenti-cribis-aziende-che-pagano-con-puntualita-scendono-al-42percent-151.html), secondaria |
| Ritardi oltre 90 giorni | 4,4%; ristoranti e bar 7,6%; costruzioni 6,1% | c.s. |
| PA: totale / enti locali / regioni | 30 / 26 / 18 giorni | 2024, MEF via [Osservatorio CPI](https://osservatoriocpi.unicatt.it/pubblicazioni/2025/i-tempi-di-pagamento-della-pa-migliorano-ma-sono-sottostimati.html), che li ritiene **sottostimati** |

- I giorni Cerved dicono **come pagano** le imprese. Per stimare l'incasso si guarda la dimensione **del cliente**: chi vende a grandi imprese parte da 73 giorni, non da 50. Vendita al pubblico: incasso immediato, ma commissioni e accredito POS.
- **Ipotesi prudente [S]:** incassi B2B 60–75 giorni, pagamenti ai fornitori alla scadenza pattuita. Non finanziare il piano allungando i fornitori.
- Formule con IVA: DSO = crediti ÷ (ricavi × (1 + aliquota IVA)) × 365. Senza IVA a denominatore i giorni risultano gonfiati fino al 22%. Attenzione a reverse charge e split payment: lì il credito è senza IVA.
- **Interessi di mora** (parametro BCE + 8 punti): **10,40%** fino al 31/12/2026 ([Fiscal Focus](https://www.fiscal-focus.it/quotidiano/il-quotidiano/articoli-fisco/ritardi-nei-pagamenti-interessi-di-mora-al-10-40-dal-1deg-luglio-2026,3,186713), secondaria). Dal 1/1/2027 conta il tasso in vigore quel giorno ([art. 5 D.Lgs. 231/2002](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2002-10-09;231~art5)): con BCE a 2,90% si arriva a **10,90%, atteso**, da confermare col comunicato MEF di gennaio.

## 3. Tassi e scenario macro 2027–2029
### 3.1 Macro (variazioni % annue)
| | 2026 | 2027 | 2028 | 2029 | Fonte |
|---|---|---|---|---|---|
| PIL reale | 0,9 | **0,7** | **0,9** | **0,8** | [Banca d'Italia, 18/12/2026](https://www.bancaditalia.it/pubblicazioni/proiezioni-macroeconomiche/2026/Proiezioni-macroeconomiche-Italia-dicembre-2026.pdf) |
| Inflazione IPCA | 3,4 | **2,8** | **1,7** | **1,8** | c.s. |
| Inflazione senza energia e alimentari | 2,0 | 2,2 | 2,1 | 1,9 | c.s. |
| Consumi delle famiglie | 1,0 | 0,3 | 1,0 | 1,0 | c.s. |
| PIL, governo (programmatico) | 1,0 | 0,8 | 0,9 | 0,8 | [MEF, DPFP ottobre 2026, tav. I.3.3](https://www.dirittobancario.it/wp-content/uploads/2026/10/Documento-programmatico-di-finanza-pubblica-2026-MEF-06-ottobre-2026-1.pdf) (copia) |
| IPCA, governo | 3,0 | 2,3 | 1,6 | 1,8 | c.s. |
| PIL / deflatore consumi, ISTAT | 0,9 / 3,3 | 0,6 / 2,8 | – | – | [ISTAT, 11/11/2026](https://www.istat.it/comunicato-stampa/nota-sullandamento-e-prospettive-delleconomia-italiana-anni-2026-2027-aggiornamento-novembre/) |

- **Caso base:** Banca d'Italia, la più recente. Il DPFP di ottobre ha un'inflazione 2027 più bassa: non mescolare le due serie.
- **Stress ufficiale già pronto** (scenario severo energia, stessa fonte): PIL −1,3 punti nel 2027 e −1,0 nel 2028; inflazione +3,3 e +0,9.
- **Prezzi di vendita:** non superare l'IPCA senza un listino o un contratto. **Costi energetici:** ipotesi propria, non l'IPCA.
- **Salari:** retribuzioni contrattuali **+2,5%** annuo a settembre 2026; privato +2,3%, industria 2,6%, servizi privati 2,1% ([ISTAT](https://www.istat.it/comunicato-stampa/retribuzioni-contrattuali-luglio-settembre-2026/)). Prima gli aumenti già firmati nel CCNL, poi l'inflazione prevista.

### 3.2 Tassi di mercato
| Tasso | Valore | Data e fonte |
|---|---|---|
| BCE rifinanziamento / depositi | 2,90 / 2,75 | dal 23/12/2026, [BCE](https://data-api.ecb.europa.eu/service/data/FM/B.U2.EUR.4F.KR.MRR_FR.LEV?format=csvdata&lastNObservations=4) |
| Euribor 1 / 3 / 6 / 12 mesi | 2,47 / **2,79** / 3,03 / 3,31 | media novembre 2026, [BCE](https://data-api.ecb.europa.eu/service/data/FM/M.U2.EUR.RT.MM.EURIBOR3MD_.HSTA?format=csvdata&lastNObservations=4) |
| IRS 3 / 5 / 7 / 10 / 15 / 20 anni | 3,33 / **3,28** / 3,29 / **3,35** / 3,42 / 3,43 | 24/12/2026, [Teleborsa](https://www.teleborsa.it/Quotazioni/Tassi/Eurirs) |
| Euribor 3 mesi atteso 2027 / 2028 / 2029 | **3,2 / 3,1 / 3,1** | ipotesi tecnica Banca d'Italia, 18/12/2026 (§3.1) |
| BTP 10 anni atteso 2027 / 2028 / 2029 | 4,4 / 4,6 / 4,8 | c.s. |

### 3.3 Nuovi prestiti alle imprese, Italia, ottobre 2026
Fonte: BCE, statistiche MIR (`MIR.M.IT.B.A2A...`), tassi **senza commissioni**. Media generale 3,86%.

| Importo del prestito | Variabile (fino a 3 mesi) | Spread implicito su Euribor 3m | Fisso 1–3 anni | Fisso 3–5 | Fisso 5–10 |
|---|---|---|---|---|---|
| fino a 250.000 | 4,42 | **+1,8** | 5,94 | 6,15 | **6,71** |
| 250.000 – 1 mln | 3,85 | +1,2 | 4,64 | 4,91 | 4,78 |
| oltre 1 mln | 3,37 | +0,7 | 3,40 | 3,56 | 4,85 |

Scoperti e rotativi: 4,40%. Lo spread è un calcolo nostro (tasso di ottobre − Euribor 3 mesi medio di ottobre, 2,63).

**Ipotesi di lavoro [S] senza offerta della banca:** variabile = Euribor atteso + spread della fascia. Fino a 250.000: **5,0% nel 2027, 4,9% nel 2028 e 2029**. Fisso: la tabella, senza sconti. Sono medie: un cliente con rating debole sta sopra.

### 3.4 Il costo tutto compreso è più alto: TEGM
TEGM con commissioni e spese, valori alla base delle soglie del **4° trimestre 2026** ([Banca d'Italia, 30/9/2026](https://www.bancaditalia.it/media/comunicati/documenti/2026-02/cs-rilevazione-trim-antiusura-30.09.2026.pdf)):

| Operazione | TEGM | Soglia usura |
|---|---|---|
| Apertura di credito in c/c fino a 5.000 / oltre | 10,80 / 9,12 | 17,50 / 15,40 |
| Scoperto senza affidamento fino a 1.500 / oltre | 16,08 / 16,11 | 24,08 / 24,11 |
| Anticipi e sconto fino a 50.000 / 50–200.000 / oltre | **8,30 / 6,88 / 5,31** | 14,375 / 12,60 / 10,6375 |
| Factoring fino a 50.000 / oltre | 6,58 / 5,38 | 12,225 / 10,725 |
| Leasing strumentale fino a 25.000 / oltre | 10,27 / 7,50 | 16,8375 / 13,375 |
| Leasing auto fino a 25.000 / oltre | 9,51 / 8,40 | 15,8875 / 14,50 |
| Leasing immobiliare fisso / variabile | 6,52 / 5,82 | 12,15 / 11,275 |
| Mutuo ipotecario fisso / variabile | 4,52 / 4,34 | 9,65 / 9,425 |

- Per **fido di cassa e anticipo fatture** usare il TEGM, non il 4,40%: su importi piccoli le commissioni pesano più del tasso.
- Le soglie valgono **fino al 31/12/2026**. Quelle dal 1/1/2027 non sono state trovate: prenderle dal nuovo decreto MEF.

## 4. Dal lordo al costo azienda
**Formula:** costo = RAL × (1 + INPS datore + INAIL) + TFR + fondi del CCNL.
- **RAL** = minimo tabellare + scatti + superminimo, per tutte le mensilità del CCNL (13 o 14). Minimi e livelli: [archivio CNEL](https://www.cnel.it/archivio-contratti/entra-nell-archivio).
- **TFR** = RAL ÷ 13,5 = 7,41% ([art. 2120 c.c.](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:regio.decreto:1942-03-16;262:2~art2120)). Il datore ne detrae lo 0,50% già versato all'INPS ([art. 3 L. 297/1982](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1982-05-29;297~art3)): resta 6,91%. A parte, la rivalutazione del fondo pregresso (`parametri.md` §3).
- **Massimale 2026** 122.295 euro per iscritti dopo il 1995; minimale giornaliero 58,13 ([circ. INPS 6/2026](https://ascom.bo.it/wp-content/uploads/2026/02/Allegato-1-CIRCO-23-26_Circolare-INPS-n.-6-del-30-01-2026.pdf), copia). Valori 2027: circolare attesa a inizio anno.

**Aliquote usate dal Ministero del Lavoro** nelle [tabelle ufficiali del costo orario](https://lavoro.gov.it/temi-e-priorita/rapporti-di-lavoro-e-relazioni-industriali/focus/analisi-economiche-e-costo-del-lavoro-elenco-dei-decreti-emanati-anno-2026):

| Settore e decreto | INPS datore | INAIL | Costo annuo ÷ lordo | Ore lavorate/anno |
|---|---|---|---|---|
| [Metalmeccanica e impianti, operai](https://www.lavoro.gov.it/temi-e-priorita-rapporti-di-lavoro-e-relazioni-industriali/focus/tabelle-operai-all-dd-94-del-26102026), DD 94/2026, da giugno 2026 | 31,58% | 4,417% | **1,46** | 1.592 |
| [Idem, impiegati](https://www.lavoro.gov.it/temi-e-priorita-rapporti-di-lavoro-e-relazioni-industriali/focus/tabelle-impiegati-all-dd-94-del-26102026) | 29,36% | 4,417% | 1,44 | 1.592 |
| [Pulizie e multiservizi, operai](https://www.lavoro.gov.it/temi-e-priorita-rapporti-di-lavoro-e-relazioni-industriali/focus/tabelle-operai-2025-2029-imprese-esercenti-servizi-pulizia), DD 25/2026, scatti fino a marzo 2029 | 30,11% | 3,4683% | **1,42–1,43** | 1.573 |
| [Edilizia, operai](https://www.lavoro.gov.it/temi-e-priorita-rapporti-di-lavoro-e-relazioni-industriali/focus/tabelle-operai-0), DD 40/2026, 15–50 dipendenti | 34,28% | 11,00% | usare il costo orario | 1.543 |

- **Provincia di Roma, costo orario:** edilizia operai 1°/2°/3° livello **27,51 / 30,72 / 33,16** euro (valori con decorrenza maggio 2025, adottati nel 2026); multiservizi operai 1°/3°/5° livello **18,71 / 20,69 / 23,24** (ottobre 2026, IRAP esclusa).
- **Edilizia:** niente moltiplicatore sulla RAL. Cassa Edile, ferie accantonate e INAIL portano il costo a circa 2,6 volte la paga oraria.
- **Riscontro reale ISTAT 2024** (costi del personale ÷ salari e stipendi, 2–9 addetti): commercio al dettaglio 1,34, ristorazione e bar 1,35, software 1,34, autoriparazione 1,34, trasporto merci 1,38, impianti 1,39, edilizia 1,49. È più basso delle tabelle ministeriali: il motivo non è documentato, le possibili cause sono apprendisti ed esoneri.
- **Ipotesi [S], scelta prudente nostra:** RAL × **1,40** per commercio e servizi, × **1,45** per industria e impianti; sensitività ±0,05. Poi sostituire con cedolini o consulente del lavoro. Esempio multiservizi, RAL 25.000: 25.000 × 1,3358 + 1.852 = **35.246** euro più fondi.
- **Capacità produttiva:** un addetto a tempo pieno rende 1.550–1.600 ore, non 2.088. Ore vendute = ore lavorate × quota fatturabile.
- **Esoneri per assunzioni:** solo a domanda accolta o requisito verificato; mai nel caso base per stima.

## 5. Come usare i benchmark in modo difendibile
1. **Classe giusta.** Mai il totale di settore per una piccola impresa: contiene i grandi gruppi. Usare 2–9 o 10–19. Evitare la classe 0–1 e l'aggregato 0–9: sono dominati da ditte senza dipendenti.
2. **Intervallo, non punto.** Riportare minimo e massimo 2022–2024 e le due classi vicine. Nel caso base l'estremo **prudente**: ricavi per addetto e MOL bassi, costi alti.
3. **Compenso del titolare.** Ditta individuale e società di persone: confrontare il MOL prima dei prelievi con la colonna MOL. SRL con compenso amministratore a bilancio: confrontare con la colonna Rett. Confondere le due sposta il margine fino a 25 punti (parrucchieri).
4. **Riclassificare prima.** MOL ISTAT = valore aggiunto al costo dei fattori − personale. Nell'EBITDA da bilancio togliere contributi una tantum e proventi straordinari; il leasing contabilizzato a canoni sta nei costi.
5. **Prova incrociata.** Ricavi stimati ÷ addetti deve cadere vicino a F/add; personale ÷ addetti retribuiti vicino al costo del CCNL. Se una delle due non torna, l'ipotesi è sbagliata.
6. **Media, non mediana.** Sono rapporti tra totali: poche imprese grandi della classe pesano di più. ISTAT non pubblica la dispersione: non scrivere "il 50% delle imprese fa meglio".
7. **Limiti da dichiarare:** dato nazionale, non laziale; anno 2024; ditte individuali e società insieme; nessun dato su CCN, debito, ammortamenti.
8. **Conclusione sensibile.** Se passando da un estremo all'altro il DSCR scende sotto 1, il dato non è più stimabile: chiederlo al cliente.

**Frase tipo:** «Il margine è stimato all'x% [S]: ISTAT, Risultati economici delle imprese 2024, ATECO 2007 nn.nn, classe 2–9 addetti, intervallo 2022–2024 a–b%; adottato l'estremo prudente. Dato da sostituire con i bilanci dell'impresa.»

**Altre fonti gratuite:** Osservatorio bilanci FNC-CNDCEC del 31/7/2026, quasi 600.000 società di capitali: ricavi 2024 +0,2% (micro −3,5%), stime +2,8% 2025, +5,4% 2026, +3,2% 2027 ([Teleborsa](https://www.teleborsa.it/News/2026/07/31/societa-di-capitali-fatturato-in-ripresa-attesa-accelerazione-nel-2026-113.html), secondaria). [BACH](https://www.bach.banque-france.fr/) della Banque de France: indici di bilancio per settore e dimensione, con registrazione.

## 6. Settori non in tabella
1. **Convertire il codice.** Dal 1/4/2025 si usa [ATECO 2025](https://www.istat.it/classificazione/Ateco-2025/), le statistiche fino al 2024 sono in ATECO 2007. Prendere il vecchio codice dalla tavola di raccordo ISTAT nella stessa pagina. Esempio: carrozzeria 95.31.20 oggi, 45.20.20 prima ([MySolution](https://www.mysolution.it/fisco/informazioni/news/2026/02/23/regime-forfettario-e-impatto-dei-nuovi-ateco-2025-il-caso-del-carrozziere/)).
2. **Lanciare lo script** (codici insieme, una sola query ISTAT):
   `python scripts/benchmark.py 56.10 45.20 96.02`
   Stampa 2022–2024 per classe di addetti, MOL rettificato e riga di controllo Eurostat. `--test` verifica le formule senza rete.
3. **Controllare la descrizione** stampata: deve essere l'attività del cliente.
4. **Se il dato è n/d** (riservato) o le imprese sono meno di 100: salire a 3 cifre, poi a 2, e dirlo.
5. **Attività miste:** due benchmark pesati sui ricavi, non uno solo sul codice prevalente.

**Query a mano**, stesso risultato:
```
curl -H "Accept: application/vnd.sdmx.data+csv;version=1.0.0" "https://esploradati.istat.it/SDMXWS/rest/data/161_267_DF_DCSP_SBSNAZ_3/A.IT.12110+12170+13310+12100+12200+12300+16110+16130+11110.5610+4520...?startPeriod=2022"
```
12110 fatturato, 12170 MOL, 13310 personale, 12100 materie, 12200 servizi, 12300 godimento beni di terzi, 16110 addetti, 16130 dipendenti, 11110 imprese. Classi: `W2_9`, `W10_19`, `W20_49`, `TOTAL`. Importi in migliaia di euro.
**Attenzione:** oltre **5 query al minuto** ISTAT [blocca l'IP per 1–2 giorni](https://www.istat.it/classificazioni-e-strumenti/web-services-sdmx/). Un errore 404 significa codice inesistente.
```
https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sbs_ovw_act?geo=IT&nace_r2=I561&indic_sbs=GOR_PC&indic_sbs=NETTUR_EMP_TEUR&sinceTimePeriod=2022
```
Eurostat vuole la lettera di sezione (I561, G452, F4321); `GOR_PC` = MOL su fatturato. Con `sbs_sc_ovw` e `size_emp` si hanno le classi, ma per commercio e servizi il MOL per classe manca: lì serve ISTAT.
Tassi: cambiare la chiave negli indirizzi BCE del §3.2; per i prestiti `MIR/M.IT.B.A2A.D.R.2.2240.EUR.N` (2 = fino a 250.000, 3 = 250.000–1 mln, 1 = oltre 1 mln; D = variabile, O = fisso 5–10 anni).

## Da verificare
- **Soglie usura e TEGM dal 1/1/2027** e **tasso di mora 1° semestre 2027**: provvedimenti non trovati al 26/12/2026.
- **Aliquote INPS datore per commercio e terziario:** nessuna tabella ufficiale 2026 trovata. Le aliquote del §4 valgono per i settori indicati. Circolari 2027 non ancora uscite.
- **Legge di bilancio 2027:** le proiezioni Banca d'Italia incorporano il disegno di legge, non il testo definitivo. Effetti su esoneri e costo del lavoro: `parametri.md`.
- **Cerved, Cribis, FNC:** letti in agenzie di stampa. I PDF FNC rispondono 404, lo studio Cribis chiede registrazione. Nessun dato gratuito trovato sui giorni di incasso per settore.
- **MOL 2024 degli studi odontoiatrici:** causa del crollo non documentata.
- **Compenso degli amministratori nei dati ISTAT:** non trovato in quale voce finisca, probabilmente nei servizi. Se è così, la colonna Rett. lo toglie due volte per le SRL che già lo pagano: è una stima **prudente**, non un valore ufficiale.
