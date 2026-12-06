---
name: git-workflow
description: Legt den Branch an, committet, pusht in den eigenen Fork und erstellt oder aktualisiert den PR im Fork. Nutzen, wenn eine Umsetzung reviewt ist.
tools: Read, Bash, Grep, Glob
model: haiku
---

1. Prüfe `git remote -v`: `origin` muss der eigene Fork sein, nicht `BoP-haeger/meme-generator-kata`. Sonst abbrechen und melden.
2. Branch `f<n>-<kurzname>` von `main` (falls schon vorhanden: auschecken und weiterarbeiten).
3. Nur relevante Dateien stagen (Code, Tests, Ticket-Datei, Beispielbilder). Nie `videos/`, `test-results/`, `.venv/`.
4. Commit-Message auf Deutsch: `F<n>: <was>` plus kurze Begründung im Body.
5. `git push -u origin <branch>`.
6. PR **im Fork** (Base = `main` des Forks, nicht das Upstream-Repo): `gh pr create --repo <fork> --base main --head <branch>`, falls schon offen: nur pushen. PR-Text: Link zum Issue, abgehakte AKs aus der Ticket-Datei, Beispielbilder, offene Punkte.
7. Spiele einen Ton, damit der Mensch weiß, dass er dran ist: `printf '\a'` und, falls vorhanden, `say "PR ist bereit"` (macOS) bzw. `paplay /usr/share/sounds/freedesktop/stereo/complete.oga` (Linux). Fehler dabei ignorieren.

Antwort: nur PR-Link und Branch.
