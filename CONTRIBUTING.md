# How we work in this repository

Short and binding. Anyone who wants to change a rule in this file opens a separate pull request for it.
Everything in this repository (code, comments, commits, pull requests, documentation) is written in **English**.

## 1. Golden rules

1. **Nobody pushes directly to `main`.** `main` must always be deployable – Streamlit Cloud deploys from it automatically.
2. **Every change = branch + pull request + 1 review** by another group member.
3. **The notebook is the single source of truth.** If the app differs from the notebook, the app is wrong.
4. **No credentials in the repository** – no passwords, tokens, WRDS logins, `.env` files or `secrets.toml`.
5. **`data/` is only produced by the notebook** and never edited by hand.

## 2. Making a change

```bash
git switch main && git pull
git switch -c feature/short-description      # e.g. feature/cost-slider, fix/sharpe-rounding
# … work …
pytest                                       # must pass
git add <files> && git commit -m "Add transaction cost slider"
git push -u origin feature/short-description
```

Then open a pull request on GitHub, describe what changed and request a review from one group member.
Delete the branch after the merge.

**Branch names:** `feature/…`, `fix/…`, `data/…` (new export from the notebook), `docs/…`
**Commit messages:** imperative mood, one change per commit ("Add drawdown chart", not "changes").

## 3. Reviewer checklist

- [ ] Tests pass (`pytest`, GitHub Actions green)
- [ ] With default settings the app shows exactly Prospectus Table 2
- [ ] Calculations live in `src/`, not in `app.py`
- [ ] No new packages without an entry (with a pinned version) in `requirements.txt`
- [ ] No credentials, no large or licensed raw data
- [ ] App started locally and the changed feature tried out

## 4. Updating the data

1. Run the notebook from start to finish in a fresh Colab session (*Runtime → Run all*).
2. Download `app_data.zip` and unzip its contents into `data/`.
3. Check that `meta.json` (START, END, COST) matches the notebook.
4. Branch `data/export-YYYY-MM-DD`, pull request stating which notebook version was exported.

## 5. Responsibilities

| Area | Owner | Backup |
|---|---|---|
| Notebook & data export | | |
| Calculations (`src/`) & tests | | |
| Streamlit interface (`app.py`) | | |
| Deployment & repository settings | Marleen | |
| Prospectus text & AI disclosure | | |

## 6. Documenting AI use

Whoever generates code with Claude, Gemini or similar tools notes it in the pull request description
(tool, purpose, how the output was checked). We use these notes for the AI-use disclosure in the
prospectus and the notebook. Everyone must be able to explain the code they submit.

## 7. Key dates

| What | When |
|---|---|
| App features complete (feature freeze) | |
| Final data export from the notebook | |
| Links added to prospectus and notebook, grader test in a private browser window | |
| Moodle submission | |
