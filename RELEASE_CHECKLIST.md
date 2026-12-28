# AlgoMentor — Day 20 Release Checklist

## A. Local verification

- [ ] Confirm the latest source files are in the project.
- [ ] Run `python -m py_compile app.py ui_helpers.py`.
- [ ] Run `python -m unittest discover -s tests -v`.
- [ ] Confirm the full suite passes locally.
- [ ] Launch with `python -m streamlit run app.py`.
- [ ] Open every sidebar page and test its main workflow.
- [ ] Test CSV, ZIP and SQLite backup downloads.
- [ ] Run the Data Quality Audit.
- [ ] Confirm the app creates/opens its local SQLite database.

## B. Protect personal data

- [ ] Keep `algomentor.db` out of Git.
- [ ] Keep exports, backups, credentials and private notes out of Git.
- [ ] Check `git status --short` before every commit.
- [ ] Do not publish real personal learning records in screenshots.

## C. GitHub release

From the project root:

```bash
git init
git add .
git status
```

Review the staged files. Confirm there is no database, virtual environment, backup, export, secret or unrelated archive.

```bash
git commit -m "Prepare AlgoMentor release"
git branch -M main
```

Create an empty GitHub repository, then use the repository URL GitHub provides:

```bash
git remote add origin <YOUR_GITHUB_REPOSITORY_URL>
git push -u origin main
```

Do not paste a guessed repository URL. Use the exact URL shown by GitHub.

## D. README screenshots

Capture screenshots from your own running application:
- Dashboard with non-sensitive sample data.
- 7-Day Practice Plan.
- Mistake Intelligence or Learning Insights.
- Data Management / Data Quality Audit.

Save them in a new `screenshots/` directory and add them to the README only after checking that no private notes or records are visible.

## E. Portfolio summary

Use `PORTFOLIO_DESCRIPTION.md` as a starting point. Keep claims accurate: describe the readiness score as a preparation summary, and describe recommendation evaluation as observational rather than causal.
