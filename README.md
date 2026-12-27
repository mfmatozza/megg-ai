# MEGG, l'assistente di studio dentro Claude

Trasforma il tuo account Claude in un collaboratore per lo studio: business plan, analisi di bilancio, adeguati assetti, pareri con fonti ufficiali, ricorsi, bandi, perizie, terzo settore. Lo strumento è gratuito: si paga solo l'account Claude.

## Quale account Claude serve

**Per lavorare sui clienti serve Claude Team o Enterprise, non un account personale.** Nell'Unione Europea i termini dei piani Free, Pro e Max li riservano a uso non professionale ([Consumer Terms, §11](https://www.anthropic.com/legal/consumer-terms)) e non offrono il contratto sul trattamento dei dati (GDPR, art. 28).

Claude Team parte da 2 utenti, 20 $ al mese a testa con pagamento annuale o 25 $ mensile, tasse escluse ([prezzi](https://claude.com/pricing), letti il 26/12/2026). Include il contratto sui dati e di base non usa i contenuti per addestrare i modelli.

L'uso dell'AI va comunicato al cliente (L. 132/2025, art. 13). Testi pronti e regole su cosa non caricare: [dati e deontologia](skills/megg/references/deontologia-dati.md).

## Installazione su Mac o Windows

Non servono Python, Git né il terminale.

1. Installa l'[app di Claude](https://claude.com/download) ed entra con il tuo account.
2. Scarica **[megg.mcpb](https://github.com/mfmatozza/megg-ai/releases/latest/download/megg.mcpb)**.
3. Nell'app di Claude apri **Impostazioni → App desktop**, premi **Gestisci** accanto a **Estensioni**, trascina lì il file e premi **Installa**. Se non si trascina: **Impostazioni avanzate → Installa estensione…** e scegli il file. Su alcuni computer basta il doppio clic sul file.
4. Apri una chat nuova e scrivi cosa ti serve.

La prima volta aspetta un minuto: Claude prepara da solo quello che manca, serve internet. Quando chiede il permesso di usare MEGG, scegli di consentirlo sempre. Su Mac può chiedere anche l'accesso alla cartella Documenti: rispondi **Consenti**.

I risultati finiscono in **Documenti → megg-risultati**, e la cartella si apre da sola alla fine. Le norme si leggono dal tuo computer: non c'è nessun sito da abilitare.

**Aggiornamenti**: quando esce una versione nuova Claude lo dice; si scarica il file e si ripete il passo 3.

## Altri modi di installarlo

Per chi usa Claude nel browser, Claude Team o Claude Code.

1. Apri [claude.ai/customize/plugins](https://claude.ai/customize/plugins).
2. **Aggiungi** (*Add*) → **Aggiungi marketplace** (*Add marketplace*) → **Aggiungi da un repository** → incolla `mfmatozza/megg-ai` → installa **megg**.
3. Verifica che creazione di file ed esecuzione di codice siano attive. Su Team le abilita il titolare: Organization settings → Plugins & skills → Policy.
4. Abilita i siti delle norme: vedi [qui sotto](#abilitare-i-siti-delle-norme).

**In Claude Code**: `/plugin marketplace add mfmatozza/megg-ai`, poi `/plugin install megg@megg-advisory`. Oppure, senza installare, scrivi `Usa questa repo: https://github.com/mfmatozza/megg-ai` seguito dalla richiesta.

## Abilitare i siti delle norme

Serve solo a chi **non** usa l'estensione dell'app.

```
www.normattiva.it
api.normattiva.it
def.finanze.it
www.italgiure.giustizia.it
titrust.crt.sectigo.com
eur-lex.europa.eu
publications.europa.eu
www.incentivitalia.gov.it
esploradati.istat.it
ec.europa.eu
```

**Claude Team o Enterprise** (lo fa il titolare, [guida](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude))
1. Apri [claude.ai/admin-settings/capabilities](https://claude.ai/admin-settings/capabilities) (**Impostazioni organizzazione → Funzionalità**, in inglese *Organization settings → Capabilities*).
2. Controlla che **Esecuzione del codice e creazione di file** (*Code execution and file creation*) sia attivo.
3. Alla voce rete scegli **Consenti uscita di rete ai gestori di pacchetti e a domini specifici** (*Allow network egress to package managers and specific domains*) e aggiungi i domini uno per uno.
4. Apri una chat nuova.

**ChatGPT, app desktop** ([guida](https://learn.chatgpt.com/codex/permission-modes)): nel menu dei permessi sotto la casella di testo scegli la voce che chiede sempre l'approvazione (*Ask for approval*) e approva i siti dell'elenco quando li chiede. Evita l'accesso completo (*Full access*): apre internet e tutti i file del computer.

**Codex cloud** ([guida](https://learn.chatgpt.com/codex/environments/cloud-environments)): Settings → Codex Cloud → Environments → **…** → Edit → Network access. Lascia spento **Allow unrestricted internet access**, attiva **Allow package manager domains** e incolla i domini in **Additional allowed domains**.

**ChatGPT nel browser**: non si può, il codice lì [non accede a internet](https://help.openai.com/en/articles/8437071-data-analysis-with-chatgpt).

## Con ChatGPT

La repo è costruita e provata su Claude. In ChatGPT va usata dall'app desktop o da Codex, scrivendo: `Scarica https://github.com/mfmatozza/megg-ai, leggi skills/megg/SKILL.md e seguilo alla lettera, script compresi, per questa richiesta:`. Nella chat web di ChatGPT il codice non può collegarsi a internet: norme e script non sono garantiti.

## Cosa scrivere

Allega i documenti e chiedi con parole tue. Se manca qualcosa, Claude lo dice e chiede una volta sola.

**Business plan e finanza**
- *Dal bilancio allegato fai un business plan a 5 anni per chiedere un mutuo di 220.000 € in 6 anni. Se mancano dati fai ipotesi prudenti e segnale.*
- *Business plan per una start-up di ristorazione ad Albano, 60 coperti. Non ho dati: dimmi cosa ti serve e parti con stime di settore.*
- *Prepara la tesoreria a 12 mesi e il DSCR da questi scadenzari.*
- *La banca chiede perché il DSCR 2027 è basso: proponi tre soluzioni e ricalcola.*

**Bilancio e crisi**
- *Analizza questi tre bilanci e dimmi i cinque problemi più seri.*
- *Relazione sugli adeguati assetti di questa società, con ciò che non si può dire dal solo bilancio.*

**Fisco e contenzioso**
- *Un agente italiano fattura provvigioni a una società croata: IVA e ritenute? Con fonti.*
- *Analizza questo avviso di accertamento notificato il 3 dicembre 2026: vizi, termini, strategia.*
- *Scrivi la bozza di ricorso sulla tesi principale e su quella subordinata.*

**Bandi, perizie, revisione, terzo settore**
- *Da visura e bilancio, quali agevolazioni aperte oggi sono compatibili? Per ognuna: ammissibile, da verificare o escluso.*
- *Controlla questa perizia di stima: calcoli, metodo, riferimenti mancanti.*
- *Prepara le carte di lavoro per la verifica trimestrale del collegio sindacale.*
- *L'associazione può restare in regime 398 o deve cambiare?*

**I tuoi Excel**
- *Controlla questo foglio: formule rotte, numeri scritti a mano, totali che non tornano.*
- *Aggiungi a questo budget il 2027 e uno scenario con ricavi a -15%, senza toccare il resto.*

**Tutti i giorni**
- *Registra questa fattura secondo il piano dei conti allegato.*
- *Verbale di assemblea per distribuire 40.000 € di utili. Lo statuto è allegato.*
- *Scrivi al cliente, senza termini tecnici, cosa cambia da gennaio.*

## Cosa ricevi

| Lavoro | File |
|---|---|
| Business plan | Excel con formule vive e scenari da cambiare con una cella, più relazione Word su carta intestata |
| Bilancio | Excel con riclassificato e indici, commento Word |
| Pareri, ricorsi, lettere | Word con fonti numerate, link e data di verifica |

Un esempio completo, con un'azienda inventata, è in [`esempi/output`](esempi/output).

## Dentro Excel

Il file del business plan resta vivo: cambi una cella gialla e si ricalcola. Per farti aiutare mentre lo hai aperto c'è il pannello ufficiale [Claude per Excel](https://claude.com/docs/office-agents/excel), incluso in Claude Team, che modifica le celle mantenendo le formule. Richiede Microsoft 365 e non gestisce le macro. I programmi di calcolo di MEGG girano in chat, Cowork e Claude Code; nel pannello di Excel non è garantito.

## Perché fidarsi dei numeri

- **I conti li fa un programma, non l'intelligenza artificiale.** Conto economico, stato patrimoniale e rendiconto sono collegati: se non quadrano il file non esce.
- **Ogni ipotesi ha un'etichetta** (dato, calcolato, stimato, ipotesi) e una fonte. Senza, il motore si ferma e dice cosa manca.
- **La cassa negativa si vede.** Compare come fabbisogno non coperto, non viene nascosta.
- **Quanto può andare male**: il piano dice di quanto possono calare i ricavi prima di non pagare più le rate.
- **Le norme si aprono e si leggono al momento**, dalle fonti ufficiali. Quello che non si riesce a verificare viene marcato.

## Come è stato provato (dicembre 2026)

- **Calcoli**: circa 6.200 celle confrontate con Excel, nessuna differenza, su un'azienda esistente e una nuova impresa.
- **Norme**: 12 quesiti con risposta controllata sui testi ufficiali, 12 giuste su 12 in due prove. Lo stesso Claude senza MEGG ne ha date 11. Sono pochi quesiti: è un'indicazione, non una garanzia.
- **Business plan**: due revisori alla cieca hanno dato 8,3 ai piani con MEGG e 8,2 a quelli senza. Il vantaggio è su norme e fonti (9,1 contro 7,3 sulle norme); chi lavora senza MEGG ha scritto documenti più scorrevoli.
- **Consumo**: un business plan completo usa circa il 30% di token in più rispetto a Claude da solo.

## Limiti, da sapere

- È un collaboratore, non un professionista: **ogni documento va riletto e firmato da chi ne risponde**.
- Le banche dati a pagamento (dottrina, riviste, massimari) non ci sono. Prassi e norme sì, giurisprudenza solo quella pubblica.
- I riferimenti riportano la data di verifica. Dopo 60 giorni, o a cambio d'anno, Claude deve ricontrollarli.
- Non invia, non deposita e non trasmette nulla.

## Personalizzarlo

- **Carta intestata**: `skills/megg/assets/studio.json` e `logo.png`.
- **Modelli dello studio**: allega un tuo Word e scrivi *usa questo come modello*.

Sviluppato da Michele F. Matozza per M.E.G.G. Advisory.
