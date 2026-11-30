# How we work in this repository

Kurz und verbindlich. Wer etwas ändern will, das hier steht, macht dafür einen eigenen Pull Request.

## 1. Goldene Regeln

1. **Niemand pusht direkt auf `main`.** `main` ist immer deploybar – Streamlit Cloud deployt automatisch von dort.
2. **Jede Änderung = Branch + Pull Request + 1 Review** durch eine andere Person.
3. **Das Notebook ist die Quelle der Wahrheit.** Weicht die App vom Notebook ab, ist die App falsch.
4. **Keine Zugangsdaten im Repo** – keine Passwörter, Tokens, WRDS-Logins, `.env`-Dateien, `secrets.toml`.
5. **`data/` wird nur vom Notebook erzeugt**, nie von Hand bearbeitet.

## 2. Ablauf einer Änderung

```bash
git switch main && git pull
git switch -c feature/kurze-beschreibung      # z. B. feature/cost-slider, fix/sharpe-rounding
# … arbeiten …
pytest                                        # muss grün sein
git add <dateien> && git commit -m "Add transaction cost slider"
git push -u origin feature/kurze-beschreibung
```

Dann auf GitHub einen Pull Request öffnen, die Vorlage ausfüllen und eine Person als Reviewer eintragen.
Nach dem Merge den Branch löschen.

**Branch-Namen:** `feature/…`, `fix/…`, `data/…` (neuer Export aus dem Notebook), `docs/…`
**Commit-Messages:** Englisch, Imperativ, eine Sache pro Commit („Add drawdown chart“, nicht „changes“).

## 3. Checkliste für Reviewer

- [ ] Tests laufen durch (`pytest`, GitHub Actions grün)
- [ ] Mit Standardeinstellungen zeigt die App exakt Prospectus Table 2
- [ ] Rechnungen stehen in `src/`, nicht in `app.py`
- [ ] Keine neuen Pakete ohne Eintrag (mit fester Version) in `requirements.txt`
- [ ] Keine Zugangsdaten, keine großen oder lizenzierten Rohdaten
- [ ] App lokal gestartet und die geänderte Funktion ausprobiert

## 4. Daten aktualisieren

1. Notebook in einer frischen Colab-Session komplett ausführen (*Runtime → Run all*).
2. `app_data.zip` herunterladen, Inhalt nach `data/` entpacken.
3. Prüfen, ob `meta.json` (START, END, COST) zum Notebook passt.
4. Branch `data/export-JJJJ-MM-TT`, Pull Request mit dem Hinweis, welche Notebook-Version exportiert wurde.

## 5. Zuständigkeiten

| Bereich | Verantwortlich | Vertretung |
|---|---|---|
| Notebook & Daten-Export | | |
| Berechnungen (`src/`) & Tests | | |
| Streamlit-Oberfläche (`app.py`) | | |
| Deployment & Repo-Einstellungen | Marleen | |
| Prospekt-Text & AI-Disclosure | | |

## 6. AI-Nutzung dokumentieren

Wer mit Claude, Gemini o. Ä. Code erzeugt, vermerkt das in der Pull-Request-Beschreibung
(Tool, wofür, wie geprüft). Daraus schreiben wir am Ende die AI-Disclosure für Prospekt und Notebook.
Jede Person muss den Code, den sie einreicht, erklären können.

## 7. Wichtige Termine

| Was | Wann |
|---|---|
| App-Funktionen fertig (Feature Freeze) | |
| Finaler Daten-Export aus dem Notebook | |
| Links in Prospekt und Notebook eingetragen, Graders-Test im Inkognito-Fenster | |
| Abgabe Moodle | |
