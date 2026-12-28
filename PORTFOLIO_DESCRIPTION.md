# AlgoMentor — Portfolio Description

## Short description

AlgoMentor is a Python and Streamlit-based DSA and internship-preparation workspace that tracks coding attempts, analyzes recurring mistakes, schedules revisions and generates personalized practice plans.

## Resume-ready project entry

**AlgoMentor | Python, Streamlit, SQLite, Pandas**

- Built a local DSA and internship-preparation platform to track coding problems, repeated attempts, solve outcomes, time spent and mistake categories.
- Developed topic-wise analytics, rule-based weakness indicators, revision scheduling, topic mastery insights and a personalized 7-day practice planner.
- Integrated Core CS, aptitude and mock-interview trackers into a preparation dashboard with data export, database health checks and data-quality auditing.
- Added unit and integration tests across the application; the Day 20 release snapshot passed 223 automated tests.

Only retain the test-count claim if the same final code version is the one you publish and the full test suite passes on your machine.

## GitHub repository description

A Streamlit-based DSA and internship preparation workspace with mistake analytics, adaptive revision scheduling, mock interviews and personalized practice planning.

## Interview explanation

I built AlgoMentor to make my own DSA and internship preparation more structured. It records not only which problems I solve, but also repeated attempts, whether I solved independently, time taken and the mistakes I made. I used those records to build topic-level analytics, revision scheduling and mistake-pattern insights. I then expanded it with Core CS, aptitude and mock-interview tracking, and a practice planner that combines revisions and weak-topic recommendations. The app uses SQLite for local persistence and Streamlit for the interface. Its recommendations are explainable heuristics rather than claims of predicting hiring outcomes.

## Be ready to explain

- Why SQLite was chosen for a local single-user application.
- How the weakness and mastery scores are calculated.
- How revision intervals change based on outcomes.
- How missing or unknown solve outcomes are handled.
- Why recommendation evaluation is observational and cannot prove causality.
- How database indexes were selected and verified with SQLite query plans.
- What the 223 tests cover and how to run them.
