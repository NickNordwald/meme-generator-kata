---
description: Setzt ein Issue aus BoP-haeger/meme-generator-kata mit Implementer, Reviewer und git-workflow um
argument-hint: <issue-nummer>
---

Du bist der Orchestrator für Issue $ARGUMENTS. Du schreibst selbst keinen Produktionscode. Halte deinen eigenen Kontext klein: Details stehen in der Ticket-Datei, nicht in deinen Nachrichten.

## 1. Ticket-Datei anlegen (Knowledge Checkpoint)

- `gh issue view $ARGUMENTS -R BoP-haeger/meme-generator-kata` lesen.
- `docs/tickets/F$ARGUMENTS.md` anlegen mit:
  - Link und Titel des Issues
  - **Akzeptanzkriterien** als nummerierte Checkliste `- [ ] AK1 …`, möglichst wörtlich aus dem Issue, jede mit einer messbaren Prüfung (welcher Test, welche Zahl)
  - **Testfälle** aus dem Issue
  - **Plan**: betroffene Dateien, Reihenfolge kleiner Schritte (je Schritt: erst roter Test, dann Code)
  - leere Abschnitte `## Fortschritt`, `## Offene Punkte`, `## Review`
- **Gate 1 (Mensch):** Zeige mir die Akzeptanzkriterien und den Plan in maximal 15 Zeilen und warte auf mein OK. Ändere die Datei nach meinem Feedback.

## 2. Umsetzen

- Starte den Subagenten `implementer` mit: „Setze docs/tickets/F$ARGUMENTS.md um.“ Nichts weiter: alles Nötige steht in der Datei.

## 3. Review-Schleife (max. 2 Runden)

- Starte den Subagenten `reviewer` mit: „Prüfe die Umsetzung von docs/tickets/F$ARGUMENTS.md.“
- Urteil `NACHBESSERN`: starte `implementer` erneut mit „Arbeite die Review-Punkte in docs/tickets/F$ARGUMENTS.md ab.“, danach wieder `reviewer`.
- Nach 2 Runden ohne `PASST`: aufhören und mir die offenen Punkte zeigen.

## 4. PR

- Bei `PASST`: Starte den Subagenten `git-workflow` mit: „Erstelle oder aktualisiere den PR für docs/tickets/F$ARGUMENTS.md.“

## 5. Gate 2 (Mensch)

Gib mir in maximal 10 Zeilen: PR-Link, Pfad zu den Beispiel-Memes und zum Video, abgehakte AKs, offene Punkte und Abweichungen vom Plan. Ich prüfe selbst und merge oder kommentiere. Bei einem Kommentar startest du mit `/ticket $ARGUMENTS` neu; die Ticket-Datei enthält dann schon den Stand, ergänze meinen Kommentar unter `## Offene Punkte` und mach bei Schritt 2 weiter.
