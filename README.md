
# Resume Matcher AI

A reproducible, CPU-friendly AI-powered resume matching project.

The project generates synthetic candidate profiles, job postings, and application outcomes for developing and testing resume-matching algorithms.

## Features

- 300 synthetic candidate profiles.
- 60 synthetic job postings.
- 1,200 application outcomes.
- Reproducible datasets using a fixed random seed.
- Realistic variations in resume skills.
- JSONL data storage.
- Automated testing with pytest.
- CPU-friendly execution.
- No paid API keys required.

## Technology Stack

- Python 3.14
- FastAPI
- Pydantic
- Scikit-learn
- Pytest

## Project Structure

```text
resume-matcher-ai/
├── src/
│   └── matcher/
│       ├── __init__.py
│       ├── data_gen.py
│       ├── taxonomy/
│       ├── ranking/
│       ├── safety/
│       └── api/
├── tests/
│   └── test_data_gen.py
├── data/
│   └── synthetic/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd resume-matcher-ai
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## Generate Synthetic Data

Run:

```powershell
python src/matcher/data_gen.py --seed 42
```

The following files will be generated inside `data/synthetic/`:

- candidates.jsonl
- jobs.jsonl
- applications.jsonl

## Run Automated Tests

```powershell
python -m pytest -v
```

The tests verify:

- Dataset sizes.
- Byte-identical output from repeated runs.
- Required candidate fields.
- Required job fields.
- Application references and outcomes.
- JSONL file validity.

## Reproducibility

The generator uses a local random number generator initialized with a fixed seed.

Running the generator with the same seed produces byte-identical JSONL files.

## Future Modules

- Taxonomy: Skill normalization and alias mapping.
- Ranking: Hybrid resume-job matching.
- Safety: Fairness and prompt guardrails.
- API: FastAPI endpoints.

## License

Academic project.
