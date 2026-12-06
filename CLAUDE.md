@AGENTS.md

# Arbeitsweise mit Agenten

Tickets werden mit `/ticket <n>` umgesetzt (siehe `.claude/commands/ticket.md`). Der Ablauf und die Rollen:

| Rolle | Datei | Aufgabe |
| ----- | ----- | ------- |
| Orchestrator | Hauptsession, `/ticket` | Ticket lesen, Ticket-Datei anlegen, Subagenten nacheinander starten, Mensch an den Gates fragen |
| `implementer` | `.claude/agents/implementer.md` | Test-first umsetzen, in kleinen Schritten |
| `reviewer` | `.claude/agents/reviewer.md` | Frischer Kontext: prüft gegen die Akzeptanzkriterien, nicht gegen den Bericht des Implementers |
| `git-workflow` | `.claude/agents/git-workflow.md` | Branch, Commits, Push in den Fork, PR im Fork |

## Gedächtnis zwischen Agenten

- `docs/tickets/F<n>.md` ist die einzige Übergabe zwischen den Agenten (Knowledge Checkpoint). Darin: Akzeptanzkriterien als Checkliste, Plan, Fortschritt, offene Punkte, Review-Ergebnis. Jeder Agent liest sie zuerst und schreibt seinen Stand hinein, bevor er endet.
- Das Original-Issue bleibt die Quelle der Wahrheit: `gh issue view <n> -R BoP-haeger/meme-generator-kata`. Weicht die Ticket-Datei ab, gilt das Issue.

## Feste Regeln

- Die Qualitäts-Prüfung (`.claude/hooks/quality-gate.sh`: ruff, ruff format, pyright, pytest) läuft als Hook automatisch, wenn ein Agent fertig sein will. Ist sie rot, ist der Agent nicht fertig.
- Nur Dateien ändern, die das Ticket braucht. Keine anderen Issues mit erledigen.
- Bestehende Tests nicht abschwächen oder löschen, um grün zu werden. Falls ein Test fachlich falsch geworden ist: in der Ticket-Datei begründen.
- Push nur in den eigenen Fork (`origin`), nie nach `BoP-haeger/meme-generator-kata`.
