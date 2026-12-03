# ADR 0001 · Struttura della repo e workflow Git

- Stato: accettata
- Data: 2026-12-02

## Contesto

Costruisco un progetto che va dall'app al cluster.
Una pipeline rilascerà ogni modifica che entra in main, quindi main deve
funzionare sempre. Voglio anche poter ritrovare, per ogni modifica, il perché.

## Opzioni

1. GitFlow: main per le release, develop per l'integrazione, più branch feature, release e hotfix.
2. Trunk-based: solo main, un branch breve per argomento, unito con una pull request.
3. Commit diretti su main, senza branch né PR.

## Decisione

Opzione 2, con queste regole:

- una sola repo con le cartelle app/, ansible/, chart/, ci/ e docs/adr/;
- un branch per argomento, collegato alla issue della board;
- ogni PR contiene "Closes #N", così il merge chiude la issue;
- solo squash merge, con il titolo della PR scritto come Conventional Commit;
- versioni SemVer con tag annotati, a partire da v0.1.0;
- un hook pre-commit in .githooks/ che controlla gli script con shellcheck e i file YAML con yamllint.

## Conseguenze

- La board si aggiorna da sola: la issue si chiude con il merge della PR.
- Gli errori negli script e nei file YAML si fermano prima del commit.
- I commit intermedi spariscono da main: restano visibili solo nella PR.
- L'hook va riattivato a ogni clone con git config core.hooksPath .githooks.
- Per un progetto da soli è un po' di lavoro in più, ma è lo stesso modo in cui si lavora in azienda.
