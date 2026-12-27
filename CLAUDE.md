# MEGG

Questa repo è uno strumento di lavoro per uno studio di commercialisti. Se l'utente ti dà il link o apre questa cartella:

1. Leggi `skills/megg/SKILL.md` e seguilo per ogni richiesta professionale.
2. Lavora in una cartella dell'utente, per esempio `clienti/<nome>/`. `clienti/` è esclusa da git: non togliere mai quella riga e non fare commit di dati di clienti.
3. `esempi/` contiene solo un'azienda inventata: serve a vedere il risultato finale, non a copiarne i numeri.

Se modifichi gli script: `python tests/test_motore.py` deve passare (`--excel` su Windows confronta ogni cella con Excel). A ogni rilascio alza `version` in `.claude-plugin/plugin.json`.

`estensione/` è la versione per l'app di Claude: `python estensione/crea.py` crea `dist/megg.mcpb`, `python estensione/prova.py cartella_nuova --rete` la prova da zero. Il file va allegato a ogni release GitHub: il link del README punta all'ultima.
