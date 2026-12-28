# AlgoMentor

**An intelligent DSA and technical-interview preparation workspace built with Python, Streamlit, Pandas and SQLite.**

AlgoMentor is a personal learning tool for tracking coding practice, understanding recurring mistakes, planning revisions, and organizing internship preparation across DSA, core computer science, aptitude and mock interviews.

It is designed to support deliberate practice. Its scores and recommendations are transparent heuristics based on the data a learner records; they are not predictions of interview or hiring outcomes.

## Features

### DSA problem and attempt tracking
- Record problems, platforms, topics, difficulty and URLs.
- Maintain multiple attempts per problem.
- Record solve outcomes, independent versus assisted solving, time taken, approach, mistakes and notes.
- Review problem and attempt history.

### Performance analytics and weakness detection
- Topic-wise and difficulty-wise performance summaries.
- Mistake distribution and independent-solving analysis.
- Rule-based topic weakness indicators with minimum-data handling.
- Topic mastery and progress-trend analysis.
- Learning consistency and activity summaries.

### Adaptive revision and mistake intelligence
- Schedule and track spaced revisions.
- Use revision outcomes to determine subsequent revision intervals.
- Identify recurring mistake patterns and topics that need attention.
- Generate explainable, rule-based recommendations.
- Evaluate before-and-after performance around recorded recommendations. These comparisons are observational and do not establish causation.

### Internship preparation
- Core CS tracker for Operating Systems, DBMS, Computer Networks and OOP.
- Aptitude tracker with section/topic performance and time analysis.
- Mock interview question bank, sessions and answer evaluations.
- Internship-readiness summary across DSA, Core CS, Aptitude and Mock Interviews.

### Personalized practice planning
- Generate a 7-day practice plan from recorded revisions, topic mastery and mistake insights.
- Configure the planning horizon and daily task capacity.
- Prioritize pending/overdue revisions and targeted practice.
- Generate the plan in memory without changing stored learning records.

### Data management and reliability
- Export supported tables to CSV and export datasets to ZIP.
- Create a SQLite database backup.
- Inspect database health, integrity and foreign-key relationships.
- Run a read-only data-quality audit for common consistency issues.
- Benchmark selected database queries and inspect SQLite query plans.
- Apply indexes to frequently filtered columns.

## Technology stack

| Technology | Role |
|---|---|
| Python | Application and analytics logic |
| Streamlit | Interactive web interface |
| SQLite | Local persistent storage |
| Pandas | Data preparation and analysis |
| unittest | Automated tests |
| C++ | The learner's competitive-programming language; not required to run the app |

## Project structure

```text
AlgoMentor/
├── app.py
├── ui_helpers.py
├── requirements.txt
├── README.md
├── apply_indexes.py
├── inspect_indexes.py
├── database/
│   ├── __init__.py
│   └── db.py
├── services/
│   ├── analytics.py
│   ├── aptitude.py
│   ├── core_cs.py
│   ├── data_management.py
│   ├── data_quality.py
│   ├── database_benchmark.py
│   ├── database_health.py
│   ├── database_indexes.py
│   ├── indexed_query_benchmark.py
│   ├── interview_analytics.py
│   ├── learning_analytics.py
│   ├── mistake_patterns.py
│   ├── mistake_recommendations.py
│   ├── pattern_trends.py
│   ├── performance.py
│   ├── practice_plan.py
│   ├── practice_recommendations.py
│   ├── progress_trends.py
│   ├── query_analysis.py
│   ├── readiness.py
│   ├── recommendation_evaluation.py
│   ├── revision.py
│   ├── revision_insights.py
│   ├── topic_mastery.py
│   ├── validation.py
│   ├── weakness.py
│   └── weakness_patterns.py
└── tests/
    └── ... automated unit and integration tests
```

## Requirements

- Python 3.10 or later recommended.
- pip.
- Windows, macOS or Linux.

## Installation

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd AlgoMentor
```

Create and activate a virtual environment.

**Windows PowerShell**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```bat
venv\Scripts\activate.bat
```

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the application

```bash
python -m streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

The SQLite database is created locally by the application. Your personal database is intentionally not included in the repository.

## Run tests

Run the complete suite from the project root:

```bash
python -m unittest discover -s tests -v
```

The Day 20 release snapshot was checked with **223 automated tests passing**. Run the command again after making changes to verify your local copy.

## Database and personal data

- The app stores learning records in a local SQLite database.
- Keep your database and exported records private.
- Back up the database before making manual schema or file changes.
- The repository `.gitignore` excludes the local database, backups, virtual environments, caches and secrets.
- Do not commit personal notes, API keys, credentials or private learning records.

## Current development status

The planned 20-day development cycle is complete:

- Days 1–5: Foundation, analytics, weakness detection, revision scheduling and revision insights.
- Days 6–9: Core CS, aptitude, mock interviews and internship-readiness tracking.
- Days 10–12: Learning analytics, mistake-pattern intelligence and recommendation evaluation.
- Days 13–15: Data management, validation, database health and query optimization.
- Days 16–17: Integration testing and interface refinement.
- Day 18: Personalized 7-day practice planning.
- Day 19: Data-quality auditing and reliability refinement.
- Day 20: Final regression testing, documentation and release preparation.

## Limitations

- Recommendations are rule-based and depend on the accuracy and completeness of manually entered records.
- Readiness scores summarize preparation activity; they do not predict selection, interview performance or hiring outcomes.
- Before-and-after recommendation evaluations are observational, not controlled experiments.
- A new or sparsely populated database may not have enough information for every insight.

## Future improvements

Possible future work includes automated data import, richer visual analytics, configurable recommendation rules, deployment, and user authentication if the project is expanded beyond a local single-user tool.

## Author

**Muskan Singh**  
Mathematics and Computing, IIT Mandi

- GitHub: [muskan18s](https://github.com/muskan18s)
- LinkedIn: [muskan-singh-7a573438](https://www.linkedin.com/in/muskan-singh-7a573438/)

---

*Built as a student project to make DSA practice and internship preparation more structured, measurable and reflective.*
