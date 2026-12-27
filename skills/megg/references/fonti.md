# Fonti ufficiali gratuite: recuperare e verificare norme, prassi, sentenze

Verificato il: 26/12/2026 (ogni URL provato oggi con curl, salvo dove è scritto diversamente)

Regola base: **nessuna citazione a memoria**. Numero, data, articolo e testo si leggono alla fonte nella sessione in corso; se la fonte non risponde, lo si dichiara nel documento. Mai inserire nei motori di ricerca o nei siti nomi, codici fiscali o dati di clienti: si cerca l'istituto, non la persona.

## 1. Strumento: `scripts/fonti.py`

Solo Python 3.9+, nessuna installazione. Lanciare `python scripts/fonti.py -h` per tutte le opzioni.

| Serve | Comando |
|---|---|
| Articolo vigente oggi | `norma "codice civile" --art 2482-bis` |
| Articolo alla data dei fatti | `norma "TUIR" --art 109 --vigenza 2025-06-30` |
| Direttiva/regolamento UE (ultimo consolidato alla data) | `ue 32006L0112 --art 168` |
| Sentenza della Corte di giustizia UE | `ue C-311/19` |
| Circolari, risoluzioni, interpelli AdE; Dogane | `prassi "holding" --ente "Agenzia delle Entrate" --anno 2026`, poi `prassi --id "{GUID}"` |
| Giurisprudenza tributaria con massime | `tributaria "raddoppio dei termini" --frase --merito --anno 2025` |
| Una decisione di Cassazione | `cassazione 18501/2025 --testo` (`--penale` per il penale) |
| Cassazione per frase esatta | `cassazione --cerca "raddoppio dei termini" --sezione 5` (**solo frase esatta**: per parole sparse usare `tributaria`) |
| Bandi e incentivi aperti | `bandi "digitalizzazione" --regione Lazio` |
| Le fonti rispondono ancora? | `test` (18 controlli live, circa un minuto) |

Codici di uscita: `0` ok; `2` richiesta scritta male; `3` non trovato, abrogato o non vigente alla data; `4` fonte giù o che rifiuta; `5` risposta dubbia, scartata. **Con codice diverso da 0 non c'è testo da usare**: riportare il messaggio, non colmare a memoria.

Leggere sempre le righe `ATTENZIONE`: scadenza della versione, testo unico non ancora applicabile, data dell'atto citata male, consolidati successivi.

## 2. Trappole che producono citazioni false

1. **Normattiva senza data mostra il futuro.** Un URN senza `!vig=` dà l'ultima versione anche se non ancora in vigore: oggi [TUIR art. 109](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1986-12-22;917~art109) risulta "abrogato", ma [al 26/12/2026](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1986-12-22;917~art109!vig=2026-12-26) è vigente fino al 31/12/2026. Mettere sempre `!vig=AAAA-MM-GG`.
2. **Il portale Normattiva non dice "non trovato".** Con un articolo inesistente o scritto male risponde HTTP 200 e mostra l'art. 1; con un atto inesistente può mostrarne un altro (chiesto il d.lgs. 14/2024, ha dato la legge 14/2024). Controllare sempre titolo dell'atto e numero dell'articolo nella pagina.
3. **In vigore non vuol dire applicabile.** I testi unici tributari sono già "vigenti" su Normattiva ma si applicano dal 1/1/2027 (sezione 3). Lo stesso vale per le modifiche con decorrenza propria: leggere le note `AGGIORNAMENTO (n)` in coda all'articolo.
4. **La numerazione cambia nei testi unici.** Il vecchio art. 109 TUIR (norme generali sui componenti del reddito) è il **118** del nuovo; il nuovo 109 è il vecchio 100 (oneri di utilità sociale). Ogni articolo dei nuovi testi unici riporta tra parentesi la norma di provenienza: usarla per la corrispondenza, mai per assonanza.
5. **Il testo dei codici sta negli allegati.** Codice civile = allegato 2 del r.d. 262/1942 (`262:2~art2086`); c.p., c.p.c., legge fallimentare, d.lgs. 346/1990 e i nuovi testi unici = allegato 1. Lo script lo sa già; a mano, senza allegato, si ottiene il decreto di approvazione.
6. **Direttive UE: il CELEX che inizia per 3 è il testo originale**, senza modifiche. Il vigente è il consolidato `0…-AAAAMMGG`.
7. **"Non trovato" non prova che una sentenza non esista.** SentenzeWeb copre circa cinque anni; CeRDEF è una selezione.
8. **Massime e OCR non sono la sentenza.** Le massime CeRDEF sono redazionali; il testo di SentenzeWeb è OCR. Per il virgolettato aprire il PDF.

## 3. Dal 1/1/2027: testi unici tributari

Decorrenza letta oggi nell'articolo finale di ciascun testo. I primi cinque erano previsti dal 2026 e sono stati rinviati dall'[art. 4, commi 1-5, d.l. 200/2025](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legge:2025-12-31;200~art4!vig=2026-12-26).

| Testo unico | Atto | Alias nello script | Decorrenza |
|---|---|---|---|
| Sanzioni tributarie | d.lgs. 173/2024 | `tu sanzioni` | [art. 102](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2024-11-05;173:1~art102!vig=2026-12-26) |
| Tributi erariali minori | d.lgs. 174/2024 | `tu tributi erariali minori` | [art. 100](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2024-11-05;174:1~art100!vig=2026-12-26) |
| Giustizia tributaria | d.lgs. 175/2024 | `tu giustizia tributaria` | [art. 131](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2024-11-14;175:1~art131!vig=2026-12-26) |
| Versamenti e riscossione | d.lgs. 33/2025 | `tu riscossione` | [art. 243](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2025-03-24;33:1~art243!vig=2026-12-26) |
| Registro e altri tributi indiretti | d.lgs. 123/2025 | `tu registro 2027` | [art. 205](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2025-08-01;123:1~art205!vig=2026-12-26) |
| IVA | d.lgs. 10/2026 | `tu iva` | [art. 171](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2026-01-19;10:1~art171!vig=2026-12-26) |
| Imposte sui redditi | d.lgs. 117/2026 | `nuovo tuir` | [art. 377](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2026-06-19;117:1~art377!vig=2026-12-26) |
| Adempimenti e accertamento | d.lgs. 141/2026 | `tu accertamento` | [art. 368](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2026-08-05;141:1~art368!vig=2026-12-26) |

- Fatti fino al 31/12/2026: citare le norme vecchie. Atti redatti nel 2027 su anni precedenti: citare la norma vigente all'epoca e, se utile, la corrispondente nuova.
- Prima di citare un testo unico nel 2027, rileggere l'articolo di decorrenza: un nuovo rinvio o il correttivo in arrivo (vedi "Da verificare") cambierebbe tutto.
- `norma "TUIR" --art N --vigenza 2027-01-01` esce con codice 3 e dice con quale data rileggere l'ultimo testo.

## 4. Gerarchia delle fonti

1. Costituzione; trattati e regolamenti UE (prevalgono sulla legge ordinaria); direttive (effetto diretto solo se chiare, precise, incondizionate, e solo verso lo Stato); CEDU come parametro interposto (art. 117 Cost.).
2. Leggi, decreti legge (controllare la conversione entro 60 giorni e le modifiche), decreti legislativi, testi unici.
3. Regolamenti: d.P.R., d.m., d.p.c.m. Provvedimenti del Direttore AdE quando la legge li delega.
4. Giurisprudenza: Corte costituzionale e CGUE vincolano; Sezioni Unite, poi sezioni semplici (la quinta per il tributario), poi merito.
5. Prassi (circolari, risoluzioni, interpelli): **non è fonte del diritto e non vincola contribuente né giudice**. La risposta a interpello vincola l'ufficio solo verso l'istante ([art. 11 l. 212/2000](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2000-07-27;212~art11!vig=2026-12-26)); l'affidamento in buona fede è tutelato dall'[art. 10](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2000-07-27;212~art10!vig=2026-12-26).
6. Principi OIC, principi di revisione, norme di comportamento CNDCEC: regole tecniche. I contratti collettivi hanno natura negoziale.
7. Dottrina, riviste, siti di settore: servono a trovare la fonte, non a sostituirla.

## 5. Verificare una citazione: quattro domande

1. **Esiste?** Aprirla con lo script. Confrontare tipo, numero, data ed ente: lo script segnala la data sbagliata delle norme.
2. **Dice questo?** Leggere l'intero articolo (o motivazione e dispositivo), non la massima. Il comma citato c'è? L'affermazione è il principio deciso, un inciso o la tesi di una parte? Il principio è stato superato dopo?
3. **Era vigente alla data dei fatti?** `--vigenza` con la data giusta: periodo d'imposta per le imposte; commissione della violazione per le sanzioni (poi verificare il favor rei e le sue deroghe); compimento dell'atto per la procedura; data del bilancio per il civilistico.
4. **È ancora valida oggi?** Rileggere con la data odierna e con il 1/1/2027. Per la prassi controllare che non sia superata da legge, sentenza o documento successivo.

Esito da annotare per ogni citazione: `verificata (fonte, data di lettura)`, `non verificabile (motivo)`, `errata (cosa dice davvero)`. Le non verificabili non entrano in un atto senza che il professionista lo sappia.

Formato: `art. 109, comma 5, d.P.R. 917/1986 (testo vigente al 30/06/2025)` + URL con `!vig=`; `Cass. civ., sez. V, ord. 7 luglio 2025, n. 18501`; `AdE, risposta a interpello n. 252 del 18/12/2026`.

## 6. Fonti una per una

### Normativa italiana
- **Normattiva, portale** (curl: sì). Permalink: `https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:<tipo>:<AAAA-MM-GG>;<numero>[:<allegato>]~art<N><suffisso>!vig=<AAAA-MM-GG>`.
  - Tipi: `legge`, `decreto.legge`, `decreto.legislativo`, `decreto.del.presidente.della.repubblica`, `regio.decreto`, `decreto` (ministeriale), `decreto.del.presidente.del.consiglio.dei.ministri`, `legge.costituzionale`; `costituzione:1947-12-27`.
  - Suffissi attaccati al numero: `art2482bis`, `art25novies`; con cifra finale serve il punto: `art19bis.1`, `art25octies.1`. `art19bis1` mostra in silenzio l'art. 1.
- **Normattiva, API Open Data** (curl: sì, senza chiave): `POST https://api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/atto/dettaglio-atto-urn` con `{"urn":"…!vig=…"}`; [documentazione ufficiale](https://dati.normattiva.it/assets/come_fare_per/API_Normattiva_OpenData.pdf). Dà date di inizio e fine della versione e un vero 404. Oggi ha risposto HTTP 500 per alcuni minuti: lo script passa allora al portale. Ricerca per parole: `/ricerca/semplice`, ma ordina solo per data; per trovare un atto è meglio WebSearch.
- **Gazzetta Ufficiale** (curl: sì). `https://www.gazzettaufficiale.it/eli/id/AAAA/MM/GG/<codice redazionale>/sg`, es. [d.lgs. 117/2026](https://www.gazzettaufficiale.it/eli/id/2026/07/03/26G00131/sg). La pagina carica il testo in riquadri: serve per la data di pubblicazione e per atti non ancora su Normattiva. [Ultimi 30 giorni](https://www.gazzettaufficiale.it/30giorni/serie_generale).

### Unione europea e CEDU
- **Cellar** (curl: sì; canale per programmi dell'Ufficio pubblicazioni UE): `http://publications.europa.eu/resource/celex/<CELEX>` con intestazioni `Accept: application/xhtml+xml` e `Accept-Language: ita`. Consolidati: elenco via SPARQL su `https://publications.europa.eu/webapi/rdf/sparql`.
- **EUR-Lex** (curl: no, risponde 202 con pagina vuota): usare il link `https://eur-lex.europa.eu/legal-content/IT/TXT/?uri=CELEX:<CELEX>` solo per citare e per il browser.
- **CELEX**: direttiva `3AAAAL####`, regolamento `3AAAAR####`, sentenza CGUE `6AAAACJ####`, Tribunale `6AAAATJ####` (l'anno è quello della causa). Es. C-311/19 = `62019CJ0311`.
- **CURIA/InfoCuria** (solo browser: a curl dà un guscio senza risultati): <https://infocuria.curia.europa.eu/>. Il testo si prende da Cellar.
- **HUDOC, Corte EDU** (curl: sì). Ricerca: `https://hudoc.echr.coe.int/app/query/results?query=contentsitename:ECHR%20AND%20appno:%22<ricorso>%22&select=itemid,docname,appno,conclusion&sort=&start=0&length=5`. Testo: `https://hudoc.echr.coe.int/app/conversion/docx/html/body?library=ECHR&id=<itemid>`; se è vuoto (HTTP 204) provare l'altra lingua. Raramente in italiano.

### Prassi
- **def.finanze.it, CeRDEF del MEF** (curl: sì; comando `prassi`). Circolari, risoluzioni e interpelli AdE fino a oggi (4.108 interpelli AdE), circolari Dogane e Monopoli aggiornate al 22/12/2026. **Non usarla per INPS**: ha 4 circolari, l'ultima del 2003. Alcuni interpelli hanno il testo solo nel PDF, che lo script linka.
- **Agenzia delle Entrate** (curl: sì): [circolari](https://www.agenziaentrate.gov.it/portale/web/guest/normativa-e-prassi/circolari), [risoluzioni](https://www.agenziaentrate.gov.it/portale/web/guest/normativa-e-prassi/risoluzioni), [interpelli](https://www.agenziaentrate.gov.it/portale/web/guest/normativa-e-prassi/risposte-agli-interpelli/interpelli), [provvedimenti](https://www.agenziaentrate.gov.it/portale/web/guest/normativa-e-prassi/provvedimenti), [modelli in bozza](https://www.agenziaentrate.gov.it/portale/strumenti/modelli/modelli-in-bozza).
- **INPS** (curl: sì): [circolari e messaggi](https://www.inps.it/it/it/inps-comunica/atti/circolari-messaggi-e-normativa.html). L'elenco è dinamico: trovare il documento con WebSearch e leggere il PDF, es. [circolare 14/2026](https://www.inps.it/content/dam/inps-site/it/scorporati/circolari-e-messaggi/2026/02/Circolare_15162/Allegati/16561_Circolare-numero-14-del-09-02-2026.pdf).
- **INAIL** (curl: sì): [circolari](https://www.inail.it/portale/it/atti-e-documenti/note-provvedimenti-e-istruzioni-operative/normativa-circolari-inail.html). **Dogane**: [circolari](https://www.adm.gov.it/portale/circolari).
- **Ministero del Lavoro** (curl: sì): [interpelli ex art. 9 d.lgs. 124/2004](https://www.lavoro.gov.it/documenti-e-norme/interpelli/Pagine/default). **INL**: [circolari](https://www.ispettorato.gov.it/documenti-e-normativa/orientamenti-giuridici-inl/circolari/) e [note e pareri](https://www.ispettorato.gov.it/documenti-e-normativa/orientamenti-giuridici-inl/note-e-pareri/).
- **ANAC** (curl: sì): [consulta i documenti](https://www.anticorruzione.it/consulta-i-documenti). **Garante privacy** <https://www.garanteprivacy.it/>, **CONSOB** <https://www.consob.it/>, **Banca d'Italia** <https://www.bancaditalia.it/>: home raggiungibili, ricerca con WebSearch.

### Giurisprudenza
- **Cassazione, SentenzeWeb** (curl: sì; comando `cassazione`): <https://www.italgiure.giustizia.it/sncass/>. Pubblico e gratuito, civile e penale, testo e PDF. Finestra mobile di circa 5 anni: prima decisione civile oggi 16/02/2021, ultima 17/12/2026. Diverso da ItalgiureWeb, riservato o a pagamento.
- **CeRDEF, giurisprudenza** (curl: sì; comando `tributaria`): Cassazione tributaria con massime, anche anteriore al 2021, e circa 64.800 decisioni di merito. Le più recenti di merito oggi sono di dicembre 2025.
- **Banca dati della giurisprudenza tributaria di merito** (curl: **bloccato**, 403; solo browser): <https://bancadatigiurisprudenza.giustiziatributaria.gov.it/>. È la raccolta completa del merito dal 2021, gratuita e senza registrazione secondo il [Dipartimento](https://www.dgt.mef.gov.it/gt/it/banca-dati-e-giurisprudenza). Non aggirare il blocco: chiedere all'utente di cercare e incollare o scaricare la sentenza. Utili anche gli [orientamenti e massimari](https://www.dgt.mef.gov.it/gt/it/orientamenti-di-giurisprudenza-tributaria).
- **Corte costituzionale**: il sito delle pronunce mostra un captcha a curl (solo browser). Senza browser: [open data](https://dati.cortecostituzionale.it/Scarica_i_dati/Scarica_i_dati), archivi ZIP in JSON/CSV/XML di pronunce e massime dal 1956.
- **TAR e Consiglio di Stato** (curl: **bloccato**, 403; solo browser): <https://www.giustizia-amministrativa.it/>.

### Lavoro, contabilità, bandi
- **CNEL, contratti collettivi** (curl: sì): [archivio](https://www.cnel.it/archivio-contratti/entra-nell-archivio) ed [elenco Excel dei CCNL di settore vigenti o ultrattivi](https://www.cnel.it/media/docs/default-source/archivio-contratti---cartelle-excel/ccnl-di-settore-vigenti-e-ultrattivi.xlsx) (aggiornato al 30/11/2026) con codice CNEL, parti firmatarie, scadenze e codici ATECO. Per minimi e tranche servono accordo e tabelle depositati, non i riassunti.
- **OIC** (curl: sì): [principi in vigore](https://www.fondazioneoic.eu/principi-contabili-category/2025/), un PDF per principio. Il nome del file riporta la data della prima versione (es. `2016-12-OIC-16`), non quella degli emendamenti: leggere dentro il PDF la sezione sull'entrata in vigore. Vedere anche gli [emendamenti di dicembre 2025](https://www.fondazioneoic.eu/oic-pubblica-gli-emendamenti-ai-principi-contabili/).
- **CNDCEC** (curl: sì): <https://www.commercialisti.it/>; [principi di revisione](https://www.commercialisti.it/principi-di-revisione/).
- **Incentivi Italia** (curl: sì; comando `bandi`): è il portale attuale, <https://www.incentivitalia.gov.it/>. Il vecchio `incentivi.gov.it` oggi ha il certificato scaduto: non usarlo. Open data [JSON](https://www.incentivitalia.gov.it/open-data/incentivi/OpenData_Incentivi.json) e CSV, aggiornati oggi, 6.305 misure, licenza CC BY 4.0 secondo [dati.gov.it](https://www.dati.gov.it/). Regioni, scadenze e beneficiari sono inseriti dagli enti e a volte sbagliati: il dataset trova, il bando decide. Integrare con [MIMIT](https://www.mimit.gov.it/it/incentivi) e [Invitalia](https://www.invitalia.it/).

## 7. WebSearch con domini consentiti

Usarlo per **trovare** il documento, poi leggerlo alla fonte. Non fidarsi del riassunto del motore: oggi ha mescolato date e numeri.

| Tema | `allowed_domains` | Esempio |
|---|---|---|
| Prassi fiscale | `agenziaentrate.gov.it` | `provvedimento direttore Agenzia delle Entrate dicembre 2026 <tema>` |
| Contributi | `inps.it` | `circolare INPS 2026 contributi artigiani commercianti aliquote` |
| Premi | `inail.it` | `circolare INAIL 2026 premi assicurativi` |
| Lavoro | `lavoro.gov.it`, `ispettorato.gov.it` | `interpello d.lgs. 124/2004 <tema> 2026` |
| Giustizia tributaria | `giustiziatributaria.gov.it`, `dgt.mef.gov.it`, `finanze.gov.it` | `massimario <tema>` |
| Bilancio | `fondazioneoic.eu`, `commercialisti.it` | `emendamenti OIC 2026 <principio>` |
| CCNL | `cnel.it` | `CCNL <settore> rinnovo codice contratto CNEL` |
| Norme e lavori parlamentari | `normattiva.it`, `gazzettaufficiale.it`, `camera.it`, `senato.it` | `decreto legislativo <tema> 2026` |

## 8. Strumenti open source opzionali (non installati, non provati)

Stato letto oggi su GitHub. Sono progetti di terzi: prima di installarli va letto il codice e serve il consenso dello studio.

| Progetto | Licenza | Stato | Copre |
|---|---|---|---|
| [LexCraft-IT/mcp-legal-it](https://github.com/LexCraft-IT/mcp-legal-it) | MPL-2.0 | v3.0.2 del 25/12/2026, 37 stelle | Il più completo: Normattiva, EUR-Lex, Cassazione, CeRDEF, CGUE, calcoli |
| [cybermerlo/normattiva-mcp](https://github.com/cybermerlo/normattiva-mcp) | MIT | attivo (25/12/2026) | API Normattiva, testo alla data |
| [adellorto/normattiva-mcp](https://github.com/adellorto/normattiva-mcp) | MIT | ultimo push 11/10/2026; versione supportata 0.1.4 | API Normattiva |
| [cyanheads/italy-legislation-mcp-server](https://github.com/cyanheads/italy-legislation-mcp-server) | Apache-2.0 | attivo (20/12/2026) | Normattiva, modifiche nel tempo |
| [avvocati-e-mac/normattiva-mcp](https://github.com/avvocati-e-mac/normattiva-mcp) | MIT (file LICENSE) | ultimo push 04/09/2026 | CLI e MCP con controlli sull'articolo |
| [matematicsolutions/it-eli-mcp](https://github.com/matematicsolutions/it-eli-mcp) | Apache-2.0 | ultimo push 21/11/2026 | Normattiva, Corte costituzionale, Cassazione, TAR/CdS |
| [Honeyfield-Org/eurlex-mcp-server](https://github.com/Honeyfield-Org/eurlex-mcp-server) | MIT | attivo (25/12/2026) | EUR-Lex |

Per la skill basta `fonti.py`; un server MCP conviene solo a chi usa Claude senza terminale.

## Da verificare

- **Art. 69-viciesnovies del TU sanzioni** (d.lgs. 173/2024), richiamato dall'art. 360 del TU accertamento: Normattiva restituisce l'art. 69 e lo script lo scarta. Leggerlo dal browser.
- **Correttivo dei testi unici**: esame preliminare in Consiglio dei ministri il 13/10/2026 secondo [Informazione Fiscale](https://www.informazionefiscale.it/testi-unici-2027-novita-riforma-fiscale) (fonte secondaria). Approvazione definitiva e pubblicazione non trovate: ricontrollare a gennaio 2027.
- **Legge di bilancio 2027 e nuovo milleproroghe**: effetti sulle decorrenze della sezione 3 non trovati oggi; ricontrollare dopo la pubblicazione in Gazzetta.
- **Fonti "solo browser"** (merito tributario, Corte costituzionale, giustizia amministrativa, InfoCuria): accertato il blocco o il guscio vuoto a curl, non provata la consultazione dal browser.
- **Portale revisione legale MEF** (`revisionelegale.rgs.mef.gov.it`): nessuna risposta a curl sull'indirizzo provato; può essere cambiato.
- **Limiti di richieste** di API Normattiva, CeRDEF e SentenzeWeb: non trovati. Lo script fa una richiesta per volta: evitare cicli massivi.
- **Mac e Linux**: script provato solo su Windows 11 con Python 3.12. SentenzeWeb non invia un certificato intermedio; se manca, lo script lo scarica dalla CA e lo accetta solo se l'impronta coincide (percorso provato oggi simulando l'errore).
