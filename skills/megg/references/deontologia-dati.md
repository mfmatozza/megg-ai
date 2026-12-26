# Uso dell'AI nello studio, dati dei clienti, antiriciclaggio

Verificato il: 26/12/2026

Leggere prima di caricare dati di clienti, scrivere atti con citazioni, preparare lettere d'incarico o fascicoli antiriciclaggio. Le condizioni Anthropic cambiano spesso: riaprire i link prima di darne conto a un cliente.

# Parte A. AI in studio

## A1. Le tre cose da sapere subito

1. **Un account Free/Pro/Max non è adatto a dati di clienti.** I [Consumer Terms per SEE e Svizzera](https://www.anthropic.com/legal/consumer-terms) (in vigore dall'8/10/2025) si rivolgono a chi agisce fuori dalla propria professione e al §11 vietano l'uso per scopi commerciali o professionali. Il titolare del trattamento è Anthropic Ireland ([Privacy Policy](https://www.anthropic.com/legal/privacy), 10/12/2026): manca il contratto da responsabile ex art. 28 GDPR. Spegnere l'addestramento **non** risolve questo punto.
2. **Il cliente va informato sempre** se si usa l'AI per la sua pratica ([art. 13 L. 132/2025](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2025-09-23;132~art13) e art. 21 c. 10 del Codice deontologico). La violazione costa fino a 3 mesi di sospensione.
3. **Ogni citazione va aperta alla fonte prima del deposito.** I giudici italiani sanzionano già (§A4).

## A2. Regole vigenti

| Fonte | Cosa impone | Stato |
|---|---|---|
| [L. 132/2025 art. 13](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2025-09-23;132~art13) | AI solo per attività strumentali e di supporto, con prevalenza del lavoro intellettuale; informazioni al cliente in linguaggio chiaro, semplice, esaustivo | In vigore dal 10/10/2025 |
| [Codice deontologico, art. 21 cc. 8-10](https://www.finanzaefisco.com/modifiche-al-codice-deontologico-e-al-codice-delle-sanzioni/) | c. 8: vietato sostituire la valutazione del professionista; c. 9: responsabilità piena, verifica di fonti e dati, controllo che il sistema sia sicuro e conforme alla privacy, competenza anche di dipendenti e collaboratori; c. 10: informare il cliente, **anche nella documentazione prodotta** | In vigore dal 21/11/2025 (Informativa CNDCEC 178/2025) |
| Codice delle sanzioni | Violazione dei cc. 8-9: sospensione fino a 6 mesi; c. 10: fino a 3 mesi ([comunicato](https://www.finanzaefisco.com/modifiche-al-codice-deontologico-e-al-codice-delle-sanzioni/)) | Idem |
| [AI Act art. 4](https://ai-act-service-desk.ec.europa.eu/it/ai-act/article-4), modificato dal Reg. UE 2026/1744 | Misure per **sostenere** l'alfabetizzazione AI di chi usa i sistemi; non serve garantire un livello specifico per persona | In vigore; testo attenuato dal luglio 2026 |
| [D.Lgs. 139/2005 art. 5](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2005-06-28;139~art5) | Segreto professionale (con eccezioni per revisione e sindaci) | Vigente |
| [Art. 622 c.p.](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:regio.decreto:1930-10-19;1398:1~art622) | Rivelazione di segreto professionale | Vigente |

**AI Act, calendario dopo l'Omnibus** ([testo adottato, PE-30/2026](https://data.consilium.europa.eu/doc/document/PE-30-2026-INIT/it/pdf); il Reg. 2026/1744 è uscito in GUUE il 24/7/2026):
- sistemi ad alto rischio dell'Allegato III: **2/12/2027** (era 2/8/2026);
- alto rischio incorporato in prodotti: **2/8/2028**;
- marcatura dei contenuti generati, per i sistemi già sul mercato: entro il 2/12/2026.
- Uno studio che usa un assistente per bozze e ricerche è di norma un *deployer* fuori dall'alto rischio. Attenzione a usi HR (selezione, valutazione del personale) e merito creditizio di persone fisiche: rientrano nelle aree dell'Allegato III, serve un'analisi dedicata.

**Guide CNDCEC.** La terza guida "L'aiuto intelligente al commercialista" (ottobre 2025) contiene in appendice una [clausola tipo per il mandato](https://www.ipsoa.it/documents/quotidiano/2025/10/27/commercialisti-clausola-contrattuale-indicare-mandato-professionale), oltre a [policy, checklist e registro dei sistemi](https://www.fiscal-focus.it/quotidiano/altre-tematiche/infoprofessioni/intelligenza-artificiale-nello-studio-professionale-nuova-guida-del-cndcec,3,178884). La clausola CNDCEC è di ottobre 2025, **anteriore** al nuovo art. 21: prevede di dare dettagli sugli strumenti "ove richiesto", mentre oggi l'informazione è dovuta d'iniziativa. Non basta copiarla.

**Dossier minimo dello studio**: elenco dei sistemi usati (strumento, piano, finalità, dati ammessi, referente); policy interna di una pagina; prova della formazione di soci e collaboratori; DPA archiviato; informativa GDPR e registro dei trattamenti aggiornati con il fornitore AI; valutazione dei rischi, e DPIA se ne ricorrono i presupposti.

## A3. Condizioni Anthropic (lette il 26/12/2026)

| | Free / Pro / Max | Team / Enterprise |
|---|---|---|
| Contratto | [Consumer Terms](https://www.anthropic.com/legal/consumer-terms): uso professionale escluso per i residenti SEE | [Commercial Terms](https://www.anthropic.com/legal/commercial-terms): controparte Anthropic Ireland, legge irlandese |
| Ruolo privacy | Anthropic Ireland **titolare** | Studio titolare, Anthropic **responsabile** ([pagina](https://privacy.claude.com/en/articles/9267385-does-anthropic-act-as-a-data-processor-or-controller)) |
| DPA | Non previsto | [DPA con clausole standard UE](https://www.anthropic.com/legal/data-processing-addendum), [incorporato automaticamente](https://privacy.claude.com/en/articles/7996862-how-do-i-view-and-sign-your-data-processing-addendum-dpa) accettando i termini |
| Addestramento | Sì, **se l'impostazione è attiva** ([regole](https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training)) | No per impostazione predefinita ([regole](https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training)) |
| Eccezioni | Conversazioni segnalate per sicurezza; feedback pollice su/giù | Feedback volontario: il titolare dell'account può **disattivarlo** in Organization settings > Data and privacy |
| Conservazione | Finché non si cancella la chat, poi entro 30 giorni dai sistemi; **fino a 5 anni** in forma de-identificata se l'addestramento è attivo ([pagina](https://privacy.claude.com/en/articles/10023548-how-long-do-you-store-my-data)) | Finché non si cancella, poi entro 30 giorni ([pagina](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data)). Solo Enterprise: [termini personalizzati](https://privacy.claude.com/en/articles/10440198-configure-custom-data-retention-controls-for-enterprise-plans), minimo 30 giorni |
| Violazioni delle regole d'uso | Contenuti fino a 2 anni, punteggi fino a 7; feedback 5 anni | Uguale |
| Dove stanno i dati | Trasferiti a server USA e altri Paesi extra SEE | **Archiviati negli USA**; elaborazione in USA, Europa, Asia, Australia ([pagina](https://privacy.claude.com/en/articles/7996890-where-are-your-servers-located-do-you-host-your-models-on-eu-servers)) |

- **Spegnere l'addestramento (piani consumer)**: Settings > Privacy > "Help Improve our AI models" su off ([istruzioni](https://privacy.claude.com/en/articles/12109829-how-do-i-change-my-model-improvement-privacy-settings)). Non recupera i dati già usati in addestramenti avviati.
- **Chat in incognito**: non usate per l'addestramento, ma **conservate 30 giorni** e, su Team/Enterprise, visibili nelle esportazioni dell'organizzazione ([pagina](https://support.claude.com/en/articles/12260368-using-incognito-chats)). Non sono "chat senza traccia".
- **Non usare i pollici** su chat con dati di clienti: l'intera conversazione viene conservata fino a 5 anni.
- **Residenza UE**: non disponibile come archiviazione su Team o Enterprise diretti. La pagina [regional compliance](https://claude.com/regional-compliance) la collega ad AWS Bedrock e Google Cloud in area europea. Con Team il trasferimento extra UE va dichiarato nell'informativa GDPR.
- **Taglia minima**: Team parte da **2 utenti** ([pagina](https://support.claude.com/en/articles/9266767-what-is-the-team-plan)), quindi è accessibile anche a uno studio piccolo.

**Regola di instradamento**

| Situazione | Dati di clienti identificabili | Dati pseudonimizzati | Solo norme, modelli, calcoli astratti |
|---|---|---|---|
| Account personale Free/Pro/Max | **No** | **No** per lavoro di studio | Uso professionale comunque escluso dai termini: passare a Team |
| Team/Enterprise con DPA, informativa e registro aggiornati | Solo se necessari e coperti dall'informativa; mai le categorie di A5 | Sì, scelta ordinaria | Sì |

Se non è chiaro quale piano è in uso, chiederlo prima di elaborare documenti di clienti.

## A4. Citazioni inventate: casi italiani verificati

| Decisione | Esito |
|---|---|
| [Trib. Siracusa, 20/2/2026 n. 338](https://www.ecnews.it/legale/procedura-civile/procedimenti-di-cognizione/intelligenza-artificiale-e-atti-processuali-la-citazione-di-precedenti-inesistenti-integra-colpa-grave-ex-art-96-c-p-c/) | Quattro precedenti con virgolettati inesistenti: colpa grave, art. 96 c.p.c., conto complessivo vicino a 30.000 € |
| [Cass. pen. sez. III, n. 23006/2026, dep. 22/6/2026](https://www.ecnews.it/legale/mondo-professione/ai-digitalizzazione/citazioni-generate-dallai-e-non-controllate-la-colpa-e-piu-grave-e-la-sanzione-sale/) | I numeri esistevano, i principi no. Ricorso inammissibile e 5.000 € alla Cassa delle ammende. L'uso dell'AI non esclude la colpa |
| [Trib. Torino, sez. lavoro, 16/9/2025 n. 2120](https://www.filodiritto.com/la-citazione-che-non-esiste-lintelligenza-artificiale-negli-atti-e-lart-13-della-legge-1322025) | Art. 96 cc. 3 e 4 c.p.c. per atto con citazioni astratte o inconferenti |
| [Trib. Latina, 23/9/2025](https://www.filodiritto.com/la-citazione-che-non-esiste-lintelligenza-artificiale-negli-atti-e-lart-13-della-legge-1322025) | Art. 96 c. 3 c.p.c., uso acritico come colpa grave |
| [Trib. Firenze, ord. 14/3/2025](https://www.filodiritto.com/la-citazione-che-non-esiste-lintelligenza-artificiale-negli-atti-e-lart-13-della-legge-1322025) | Condanna esclusa per mancata prova di malafede e danno, ma omessa verifica censurata |

Sono decisioni lette in commenti, non nel testo integrale: prima di citarle in un atto, scaricarle. Non sono emersi casi tributari di condanna del difensore; il principio vale comunque anche davanti alle Corti di giustizia tributaria.

**Protocollo citazioni (obbligatorio per ricorsi, memorie, pareri, interpelli)**
1. Claude indica la fonte solo se l'ha aperta nella sessione; altrimenti scrive "DA VERIFICARE".
2. Per ogni sentenza: organo, sezione, numero, anno, data di deposito, link o file, e il passo che sostiene la tesi.
3. Un professionista apre la fonte e spunta tre cose: **esiste**, **dice quello**, **è ancora attuale**. In Cassazione 23006 i numeri erano reali e il contenuto no: controllare solo il numero non basta.
4. Niente virgolette se il testo non è stato copiato dalla fonte.
5. Rileggere l'atto per togliere frasi di servizio del chatbot (sanzionate dal Tribunale di Verona, 16/2/2026, [resoconto](https://www.ecnews.it/legale/mondo-professione/ai-digitalizzazione/citazioni-generate-dallai-e-non-controllate-la-colpa-e-piu-grave-e-la-sanzione-sale/)).
6. Conservare la tabella delle verifiche nel fascicolo.

## A5. Cosa non caricare e come pseudonimizzare

**Mai, con nessun piano:**
- SOS, bozze di SOS, valutazioni di sospetto, richieste della UIF o dell'autorità giudiziaria (§B6);
- credenziali, SPID, PIN, firme digitali, codici di home banking, deleghe con codici;
- documenti d'identità, IBAN completi, estratti conto non oscurati;
- dati sanitari, giudiziari, sindacali, religiosi (anche spese mediche del 730 e scelta dell'8 per mille);
- dati di minori; operazioni price sensitive; atti coperti da un accordo di riservatezza che vieta terzi fornitori.

**Metodo in 5 passi**
1. **Minimizza**: estrai le sole righe utili. Un piano dei conti o un bilancio con saldi spesso basta.
2. **Sostituisci** in modo coerente: `CLIENTE_A`, `FORNITORE_01`, `SOCIO_1 (60%)`, `IMMOBILE_1`. Via CF, P.IVA, indirizzi, targhe, PEC, REA, numeri di atto, nomi dei file.
3. **Attenua**: anno al posto della data esatta, provincia al posto del Comune, importi arrotondati se il calcolo lo consente.
4. **Tabella di corrispondenza fuori da Claude**, con accesso limitato.
5. **Rileggi** chiedendoti se chi conosce la zona riconoscerebbe il cliente. Se sì, togli altro.

Controllare anche metadati, commenti, fogli nascosti, intestazioni dei PDF. I dati pseudonimizzati **restano dati personali**: riducono il rischio, non fanno uscire dal GDPR.

## A6. Bozze da adattare

**Informativa breve al cliente** (allegata al mandato, richiamata nei documenti prodotti)

> Nello svolgimento dell'incarico lo Studio può usare sistemi di intelligenza artificiale generativa, oggi [Claude, piano ___, fornito da Anthropic Ireland Ltd]. Li usiamo per: [ricerca normativa, sintesi di documenti, prime bozze, controlli di calcolo]. Non li usiamo per decidere al posto nostro: valutazioni, scelte e firma restano del professionista incaricato, che verifica fonti, dati e risultati.
> I dati inseriti sono limitati al necessario e, quando possibile, resi non direttamente riconducibili a Lei. Il fornitore agisce come responsabile del trattamento, non usa i dati per addestrare i propri modelli secondo le condizioni contrattuali applicate e li conserva anche negli Stati Uniti, con le garanzie indicate nell'informativa privacy.
> Può chiederci in ogni momento chiarimenti o di non usare questi strumenti per la Sua pratica. Nessuna decisione che La riguarda è presa in modo automatizzato.

**Clausola per la lettera d'incarico**

> *Uso di sistemi di intelligenza artificiale.* 1. Il Professionista può avvalersi dei sistemi indicati nell'Allegato __ per sole attività strumentali e di supporto, ai sensi dell'art. 13 L. 132/2025 e dell'art. 21 del Codice deontologico; la prestazione resta prevalentemente frutto del suo lavoro intellettuale. 2. Il Professionista controlla i risultati e ne risponde; l'uso di tali sistemi non limita la sua responsabilità. 3. I dati del Cliente sono trattati secondo il GDPR e l'informativa allegata, con fornitori vincolati da contratto ai sensi dell'art. 28. 4. Il Professionista comunica al Cliente le modifiche rilevanti dell'Allegato. 5. Il Cliente può chiedere per iscritto l'esclusione di tali sistemi; le parti concordano gli eventuali effetti su tempi e compenso. 6. Il Cliente dichiara di aver ricevuto l'informativa.

**Dicitura nel documento prodotto**: "Documento predisposto con il supporto di strumenti di intelligenza artificiale e verificato da [professionista]". Usarla solo se la verifica è avvenuta davvero.

Le frasi su responsabile, addestramento e conservazione sono vere **solo con un piano commerciale**: con Pro o Max sarebbero false.

# Parte B. Antiriciclaggio

## B1. Quadro e scadenze

- Norma: [D.Lgs. 231/2007](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art17), testo aggiornato al 23/7/2026 ([D.Lgs. 10/6/2026 n. 122](https://www.gazzettaufficiale.it/eli/id/2026/07/08/26G00140/sg)).
- [Regole tecniche CNDCEC](https://informazionefiscale.it/IMG/pdf/regole-tecniche-antiriciclaggio-2025.pdf), delibera n. 9 del 16/1/2025; modulistica aggiornata con [Informativa 57/2026](https://www.fiscal-focus.it/quotidiano/altre-tematiche/infoprofessioni/antiriciclaggio-il-cndcec-aggiorna-modulistica-e-istruzioni-operative-per-i-commercialisti,3,183069), esemplificativa e non obbligatoria.
- **Autovalutazione dello studio (RT1)**: il termine per aggiornarla era il **27/5/2026** (un anno dall'Analisi nazionale dei rischi, [resoconto](https://www.ipsoa.it/documents/quotidiano/2026/03/30/commercialisti-autovalutazione-rischio-entro-27-maggio-2026-modelli)). Se manca, è la prima cosa da sanare. Neo iscritti: entro il 31/12 dell'anno successivo.
- [**Istruzioni UIF del 18/12/2025**](https://www.dirittobancario.it/wp-content/uploads/2025/12/Provvedimento-UIF-18-dicembre-2025-Istruzioni-per-le-segnalazioni-di-operazioni-sospette.pdf), applicabili dal **1/7/2026**: sostituiscono il provvedimento del 4/5/2011.
- **Dal 10/7/2027** si applica il Reg. UE 2024/1624. Lo [schema MEF](https://www.dirittobancario.it/wp-content/uploads/2026/11/Documento-consultazione-schema-AML-final-MEF.pdf) in consultazione fino al 14/12/2026 **abroga il D.Lgs. 231/2007** dalla stessa data: non è ancora legge. Fino ad allora vale tutto quanto segue.

## B2. Quando e come fare l'adeguata verifica

- **Quando** ([art. 17](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art17)): conferimento dell'incarico; operazione occasionale da 15.000 €; sempre in caso di sospetto o dubbi sui dati. Esclusi la mera redazione e trasmissione di dichiarazioni fiscali e gli adempimenti di amministrazione del personale (c. 7).
- **Cosa** ([art. 18](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art18)): cliente, esecutore e suoi poteri, titolare effettivo, scopo e natura, controllo costante. Prima dell'incarico; a basso rischio si può completare entro 30 giorni.
- **A distanza** ([art. 19](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art19)): SPID o CIE con livello almeno significativo, firma digitale, atto pubblico, cliente già identificato con dati aggiornati.
- Se non si riesce a completarla: **astenersi** e valutare la SOS ([art. 42](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art42)).
- Il cliente fornisce le informazioni **per iscritto** ([art. 22](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art22)).

## B3. Rischio: calcolo secondo le Regole tecniche 2025

**Inerente (Tab. 1 e 2)**

| Punteggio | Prestazioni |
|---|---|
| 1 non significativo | Collegio sindacale senza revisione, visto di conformità, pareri, CTP, difesa in giudizio, incarichi giudiziari, OdV, docenza, invii telematici: valgono le **regole di condotta** (di solito copia della nomina o del documento). L'obbligo di SOS resta |
| 2 poco | Consulenza tributaria e contrattuale, valutazioni, amministrazione e liquidazione non giudiziale |
| 3 abbastanza | **Tenuta della contabilità**, bilancio, **revisione legale**, consulenza societaria continuativa, costituzione di enti e trust, business plan per fondi pubblici |
| 4 molto | Finanza straordinaria |

**Specifico**, voti da 1 a 4: tabella A (cliente: natura giuridica, attività, comportamento, area) e tabella B (prestazione: tipologia, modalità, importo, frequenza, ragionevolezza, area). Media = (A + B) / 10. Per contabilità, revisione e consulenza continuativa generica si usa **solo A / 4**.

**Effettivo = 30% inerente + 70% specifico**

| Valore | Livello | Misure |
|---|---|---|
| 1 - <1,6 | Non significativo | Regole di condotta (Tab. 1) o semplificate |
| 1,6 - <2,6 | Poco | Semplificate |
| 2,6 - <3,6 | Abbastanza | Ordinarie |
| 3,6 - 4 | Molto | Rafforzate |

Esempio: contabilità (3), tabella A = 9/4 = 2,25 → 0,9 + 1,575 = **2,475**, semplificate. Il numero non decide da solo: PEP, Paesi ad alto rischio e altri casi dell'[art. 24](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art24) portano alla rafforzata; un sospetto esclude la semplificata.

Autovalutazione dello studio: residuo = 40% inerente + 60% vulnerabilità, stesse fasce. Controllo costante: per la semplificata le Regole indicano a titolo di esempio una cadenza **triennale**; per le altre la frequenza cresce con il rischio e va fissata e motivata dallo studio.

## B4. Titolare effettivo

- **Criteri in cascata** ([art. 20](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art20)): oltre il **25%** diretto o indiretto; poi controllo (voti, influenza, vincoli); in via residuale chi ha rappresentanza o amministrazione, **annotando perché** si è usato il criterio residuale.
- **Fondazioni e associazioni riconosciute**: cumulativamente fondatori in vita, beneficiari individuati, titolari di rappresentanza, direzione e amministrazione.
- La copia del documento del titolare effettivo non è richiesta dalle Regole tecniche, salvo dubbi sui dati.
- **Registro dei titolari effettivi: ancora sospeso** ([punto al 1/12/2026](https://www.dirittobancario.it/art/il-registro-dei-titolari-effettivi-dove-eravamo-rimasti/)). La CGUE (21/5/2026, C-684/24 e C-685/24) ha dato un esito favorevole al modello italiano, ma restano la sospensione del Consiglio di Stato, con udienza a maggio 2027, e i decreti attuativi mancanti. Quindi: nessun obbligo di comunicazione attivo, nessuna consultazione possibile, **titolare ricostruito da visure, libro soci, statuti, dichiarazione del cliente**.
- Quando riaprirà: accreditamento alla CCIAA e obbligo di segnalare le difformità (art. 21-ter). La consultazione non sostituirà la verifica.

## B5. Fascicolo del cliente e conservazione

**Schema**
1. Scheda: cliente, incarico, data, professionista responsabile.
2. Documento del cliente e dell'esecutore; prova dei poteri.
3. Titolare effettivo: dichiarazione firmata, grafico della catena, percentuali calcolate, criterio usato, motivazione se residuale.
4. Dichiarazione PEP; scopo e natura dell'incarico; origine dei fondi se rilevante.
5. Visura, statuto, bilancio; riscontri su fonti aperte, con data.
6. Calcolo del rischio con motivazione per voce; misura applicata.
7. Lettera d'incarico; per le operazioni: data, importo, causale, mezzi di pagamento.
8. Controllo costante: date, esiti, prossima scadenza.

**Le SOS e le valutazioni di sospetto stanno in un archivio separato**, ad accesso limitato, mai nel fascicolo consultabile dallo staff o dal cliente.

- Conservazione: **10 anni** dalla cessazione ([art. 31](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art31)); acquisizione tempestiva, integra e datata ([art. 32](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art32)).
- Sanzioni base: omessa conservazione 2.000 € ([art. 57](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art57)); omessa SOS 3.000 €, da 30.000 a 300.000 nei casi gravi ([art. 58](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art58)).
- Contante: vietati i trasferimenti da **5.000 €** ([art. 49](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art49)). La sola violazione, senza sospetto, si comunica al MEF entro 30 giorni ([art. 51](https://www.dirittobancario.it/wp-content/uploads/2025/12/Provvedimento-UIF-18-dicembre-2025-Istruzioni-per-le-segnalazioni-di-operazioni-sospette.pdf)): non è una SOS.

## B6. Anomalie e segnalazione

**Indicatori UIF** ([provvedimento 12/5/2023](https://www.dirittobancario.it/wp-content/uploads/2023/05/Provvedimento-UIF-12-maggio-2023.pdf), 34 indicatori, dal 1/1/2024). Rilevanti per tutti: 1-8 (soggetto) e 9-14 (operatività). Per lo studio aggiungere: 20 profili fiscali e societari, 21 operatività soggetta a revisione, 26-27 cripto-attività, 28-30 mandati fiduciari e trust, 31 crediti e procedure concorsuali. Per fondi pubblici: [comunicazione UIF del 31/3/2026](https://www.dirittobancario.it/art/sos-indicatori-di-anomalia-sulluso-di-risorse-pubbliche/). Un indicatore da solo non obbliga a segnalare e la sua assenza non esonera.

**Sequenza**
1. Il collaboratore riferisce **a voce o su canale riservato** al professionista.
2. Il professionista valuta elementi soggettivi e oggettivi. Se esclude il sospetto, conserva una traccia breve dei motivi (Istruzioni UIF).
3. Se il sospetto c'è: SOS **senza ritardo e prima di eseguire** l'operazione, salvo le eccezioni dell'[art. 35](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art35).
4. Invio dal professionista su Infostat-UIF o tramite il CNDCEC, se il canale è disponibile ([art. 37](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art37)).
5. Negli studi associati e nelle STP l'obbligo resta **personale**: il referente SOS non coincide automaticamente con il legale rappresentante ([Informativa CNDCEC 100/2026](https://commercialisti.brescia.it/images/Informativa_n._100-2026.pdf)).
6. Esonero per informazioni ricevute esaminando la posizione giuridica del cliente o difendendolo in giudizio (art. 35 c. 5): valutarlo per iscritto.

> **Divieto assoluto ([art. 39](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art39)): non dire al cliente, né a terzi, che una SOS è stata fatta, è in valutazione o che ci sono approfondimenti.** Vale anche per e-mail, note in fattura, motivazioni del recesso, risposte a richieste di accesso ai dati. Dissuadere il cliente da un'attività illecita non è violazione. Rivelare l'identità del segnalante è reato, reclusione da 2 a 6 anni ([art. 38 c. 3-bis](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2007-11-21;231~art38)).

## B7. Cosa può fare Claude

| Può preparare (dati pseudonimizzati) | Non deve fare |
|---|---|
| Check-list dei documenti e lettera **neutra** di richiesta | Decidere se il cliente è a basso rischio o se c'è sospetto |
| Calcolo di quote indirette e grafico della catena | Dichiarare chi è il titolare effettivo senza documenti |
| Foglio del rischio con formule e campi per la motivazione | Inventare punteggi o motivazioni mancanti |
| Scadenzario del controllo costante e dell'autovalutazione | Ricevere, scrivere o conservare SOS e note di sospetto |
| Bozza di procedura interna, materiale formativo, sintesi degli indicatori | Inviare dati a Infostat, CCIAA o al cliente |
| Elenco di incongruenze documentali da far valutare al professionista | Scrivere al cliente testi che facciano capire l'esistenza di verifiche |

Se in una conversazione emerge un possibile sospetto: **non approfondire in chat**, non creare file, non nominarlo in bozze per il cliente. Rispondere solo che il punto va portato di persona al professionista responsabile. Le [Istruzioni UIF](https://www.dirittobancario.it/wp-content/uploads/2025/12/Provvedimento-UIF-18-dicembre-2025-Istruzioni-per-le-segnalazioni-di-operazioni-sospette.pdf) ammettono strumenti di AI per selezionare anomalie solo con dati verificabili e valutazione umana.

## Da verificare

- **Uso professionale di Pro/Max nel SEE**: il testo dei Consumer Terms è chiaro, ma non ho trovato una pagina Anthropic che spieghi come sono trattati i professionisti che li sottoscrivono. Chiedere conferma scritta ad Anthropic se si vuole restare su quei piani.
- **Team/Enterprise con archiviazione UE**: nessuna opzione trovata; da chiedere al commerciale. L'elenco dei subresponsabili ([pagina](https://www.anthropic.com/subprocessors)) non era leggibile in automatico.
- **Reg. UE 2026/1744**: letto nel testo adottato e nella scheda della Commissione; EUR-Lex non raggiungibile.
- **Codice deontologico**: letto nel comunicato CNDCEC, non nel testo consolidato. **Terza guida e modulistica 57/2026**: solo resoconti.
- **App. Bologna 1352/2026 e Cass. pen. sez. VII 11431/2026** su citazioni inventate: segnalate ma non confermate in modo sufficiente. **Non citarle.**
- **Garante privacy**: nessun provvedimento specifico trovato su commercialisti e chatbot.
- **Canale CNDCEC per le SOS**: riattivato nel 2023; operatività dopo il 1/7/2026 non confermata.
- **Recepimento del pacchetto AML**: decreto definitivo e nuove regole tecniche non ancora disponibili; rifare questa parte prima del 10/7/2027.
