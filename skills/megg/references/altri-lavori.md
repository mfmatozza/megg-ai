# Altri lavori di studio

Procedure brevi. Soglie, termini e aliquote non sono qui apposta: si prendono da `parametri.md` o si verificano con `fonti.md`.

## Contratti: redazione e revisione

1. Chiedi o ricava: da che parte sta il cliente, legge applicabile, valore, durata, cosa lo preoccupa.
2. **Revisione**: tabella con clausola e articolo, cosa dice, rischio per il cliente (alto/medio/basso), testo alternativo pronto. Poi le clausole che **mancano**: recesso, risoluzione, garanzie, responsabilità e tetto, riservatezza, dati personali, foro, forma delle modifiche.
3. Controlli fissi: poteri di firma, clausole vessatorie da approvare a parte (artt. 1341-1342 c.c.), penali riducibili (1384), interessi e usura nei finanziamenti, registrazione e imposta, IVA o registro, solidarietà fiscale e retributiva negli appalti, golden power e antitrust solo se plausibili.
4. **Cessione d'azienda o quote**: debiti (2560 c.c.), contratti (2558), lavoratori (2112), divieto di concorrenza (2557), responsabilità tributaria del cessionario e certificato dei carichi pendenti, dichiarazioni e garanzie, aggiustamento prezzo su PFN e circolante con definizione numerica.
5. **Redazione**: niente parti inventate. Dati mancanti come `[___]`: `documento.py` li segnala.

## Atti societari

Verbali di assemblea e CdA, determine, situazioni patrimoniali, relazioni ex 2482-bis.
- Prima leggi lo **statuto**: convocazione, quorum, videoconferenza, maggioranze derogate.
- Struttura: data, luogo, presenti e quote, quorum verificato, presidente e segretario, ordine del giorno, discussione, voto con percentuali, delibera, chiusura, firme.
- Dividendi: utile realmente distribuibile dopo riserva legale, perdite, costi capitalizzati, riserve indisponibili. Verifica regime fiscale del socio e registrazione del verbale.
- Compenso amministratore: delibera **anteriore** al periodo, coerenza con lo statuto, ragionevolezza, trattamento previdenziale.
- Segnala quando serve il notaio.

## Contabilità

- **Fattura**: identifica natura IVA, territorialità, momento di effettuazione, detraibilità, deducibilità, ritenute, cespite o costo, competenza. Restituisci scrittura in partita doppia (dare = avere), codice IVA, conto del **piano dei conti fornito** con il suo codice, e i dubbi. XML FatturaPA: leggi `TipoDocumento`, `Natura`, `EsigibilitaIVA`, `DatiRitenuta`, non solo il totale.
- **Riconciliazioni**: abbina per importo, data e riferimento; elenca abbinati, non abbinati per lato, differenze spiegate. Il totale deve quadrare al centesimo. Per file lunghi scrivi uno script, non abbinare a mano.
- **Unione di Excel**: aggiungi colonna file e foglio di origine, non cancellare duplicati, riconcilia i totali.
- **Scritture di chiusura**: ratei, risconti, fatture da ricevere, ferie e TFR, ammortamenti, svalutazioni, rimanenze, imposte. Per ognuna documento di supporto.

## Dichiarazioni e controlli

Prepari prospetti e controlli, non trasmetti. Confronta anno su anno, spiega scostamenti oltre il 10%, quadra dichiarazione con contabilità e certificazioni. Oneri detraibili: elenco con documento, tracciabilità, limite, importo ammesso.

## Lavoro

Cerca il **CCNL applicato** nel testo depositato (CNEL) e il livello. Contestazione disciplinare: fatto preciso con data e luogo, tempestività, termine a difesa, nessuna sanzione anticipata. Licenziamento: causale, prova, procedura, preavviso, costi e rischio in caso di impugnazione. Costo del lavoro: `benchmark.md`. Per i casi contenziosi segnala il consulente del lavoro o l'avvocato.

## Recupero crediti

Sequenza: verifica del credito (contratto, consegna, fatture, riconoscimento) e della prescrizione, sollecito, messa in mora via PEC con interessi D.Lgs. 231/2002 calcolati per giorni, solvibilità del debitore, piano di rientro con riconoscimento di debito, decreto ingiuntivo a cura dell'avvocato. Ricorda nota di credito IVA e deducibilità della perdita.

## Successioni e passaggio generazionale

Albero familiare con quote legittime, elenco beni con titolo e valore, donazioni precedenti, franchigie e aliquote verificate, agevolazione per azienda e partecipazioni di controllo con i suoi vincoli, scadenza della dichiarazione. Confronta gli strumenti (donazione, patto di famiglia, holding, trust) in una tabella costi, vincoli, rischi.

## Holding, conferimenti, PEX

Ricostruisci date di acquisto e costo fiscale di ogni partecipazione. Verifica separatamente ogni requisito, con documento. Leggi la **versione vigente** delle norme: soglie minime e regole sui conferimenti sono cambiate di recente. Esamina abuso del diritto (art. 10-bis Statuto): valide ragioni economiche scritte prima dell'operazione. Chiudi con confronto fiscale numerico tra alternative.

## Comunicazioni ai clienti

Una pagina: cosa cambia per te, cosa devi fare, entro quando, cosa ti serve da noi. Niente articoli di legge nel corpo, in nota se servono. Mai promettere l'esito. Circolare di studio: solo norme verificate, data in evidenza, esempio numerico, tabella scadenze.

## Rassegna delle novità

Su richiesta: Gazzetta Ufficiale, Agenzia delle Entrate, INPS, MIMIT, CNDCEC per il periodo indicato. Per ogni voce: cosa cambia, chi riguarda, da quando, azione, link. Massimo 10 voci, le irrilevanti per il tipo di clientela si omettono.

## Preventivi e lettere d'incarico

Oggetto delimitato, esclusioni, dati che deve dare il cliente e termini, compenso e criteri, durata, recesso, limiti di responsabilità, polizza, privacy, antiriciclaggio, informativa sull'uso di sistemi di AI (testo in `deontologia-dati.md`).

## Agenti e provvigioni a committenti esteri

Schema verificato il 27/12/2026 su un caso agente italiano, preponente UE; riaprire gli articoli con `fonti.py`.

- **IVA**: servizio a soggetto passivo estero, luogo del committente (art. 7-ter DPR 633/1972, dal 2027 art. 17 D.Lgs. 10/2026). Nessuna IVA, dicitura "inversione contabile", controllo VIES. Non usare l'art. 9 n. 7: per l'Agenzia riguarda i committenti stabiliti in Italia (circ. 37/E/2011).
- **Intrastat servizi**: escluso se nello Stato del committente l'operazione è esente o non imponibile (art. 50 c. 6 DL 331/1993): farselo confermare per iscritto.
- **Ritenuta** (art. 25-bis DPR 600/1973, dal 2027 art. 39 D.Lgs. 33/2025): il non residente è sostituto solo con stabile organizzazione o base fissa in Italia.
- **ENASARCO**: conta dove lavora l'agente, non dove sono i clienti. Se opera in Italia l'interpello Min. Lavoro 32/2013 lo ritiene dovuto anche con preponente senza sede qui; legge e regolamento parlano di "sede o dipendenza in Italia". Punto controverso: dirlo.
