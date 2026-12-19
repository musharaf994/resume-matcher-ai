
import argparse
import json
import random
from datetime import datetime, timedelta
from pathlib import Path


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data" / "synthetic"

# Six-month dataset period
START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 6, 30, 23, 59, 59)


CITIES = [
    "Skardu",
    "Islamabad",
    "Lahore",
    "Karachi",
    "Gilgit",
    "Peshawar",
    "Quetta",
    "Rawalpindi"
]


# Different formats represent realistic messy resume data
SKILL_VARIANTS = [
    "Python",
    "python ",
    "PYTHON",
    "Java",
    "JavaScript",
    "React",
    "Node.js",
    "NodeJS",
    "nodejs ",
    "SQL",
    "MySQL",
    "PostgreSQL",
    "Machine Learning",
    "machine learning",
    "FastAPI",
    "Django",
    "HTML",
    "CSS",
    "Git",
    "Docker",
    "C++",
    "Data Analysis"
]


JOB_TEMPLATES = [
    ("Python Developer", ["Python", "SQL"], ["Django", "FastAPI"]),
    ("Frontend Developer", ["JavaScript", "React"], ["HTML", "CSS"]),
    ("Backend Developer", ["Python", "SQL"], ["Docker", "Node.js"]),
    ("Data Analyst", ["Python", "SQL"], ["Data Analysis"]),
    ("ML Engineer", ["Python", "Machine Learning"], ["SQL", "Docker"]),
    ("Full Stack Developer", ["JavaScript", "Python"], ["React", "NodeJS"]),
    ("Software Engineer", ["Python", "Git"], ["Java", "Docker"]),
    ("Database Developer", ["SQL", "MySQL"], ["PostgreSQL", "Python"])
]


def random_timestamp(rng):
    """Generate a random timestamp within the six-month period."""
    duration = int((END_DATE - START_DATE).total_seconds())
    seconds = rng.randint(0, duration)

    timestamp = START_DATE + timedelta(seconds=seconds)

    return timestamp.isoformat(timespec="seconds")


def generate_candidates(rng):
    """Generate 300 synthetic candidate profiles."""
    candidates = []

    for i in range(1, 301):

        # Include fresh graduates
        if i <= 105:
            years_exp = 0
        else:
            years_exp = rng.randint(1, 12)

        # Include candidates with sparse skill information
        if i <= 35:
            skill_count = rng.randint(0, 3)
        else:
            skill_count = rng.randint(2, 8)

        raw_skills = rng.sample(SKILL_VARIANTS, skill_count)

        if raw_skills:
            resume_text = (
                f"Candidate with {years_exp} years of experience. "
                f"Skills include: {', '.join(raw_skills)}."
            )
        else:
            resume_text = (
                "Recent graduate seeking an entry-level "
                "software development opportunity."
            )

        candidate = {
            "candidate_id": f"C{i:03d}",
            "city": rng.choice(CITIES),
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text
        }

        candidates.append(candidate)

    return candidates


def generate_jobs(rng):
    """Generate 60 synthetic job postings."""
    jobs = []

    for i in range(1, 61):

        title, required, preferred = rng.choice(JOB_TEMPLATES)

        job = {
            "job_id": f"J{i:03d}",
            "title": title,
            "required_skills": list(required),
            "preferred_skills": list(preferred),
            "created_at": random_timestamp(rng)
        }

        jobs.append(job)

    return jobs


def generate_applications(rng, candidates, jobs):
    """Generate 1,200 unique candidate-job application outcomes."""

    all_pairs = [
        (candidate["candidate_id"], job["job_id"])
        for candidate in candidates
        for job in jobs
    ]

    selected_pairs = rng.sample(all_pairs, 1200)

    applications = []

    for candidate_id, job_id in selected_pairs:

        application = {
            "candidate_id": candidate_id,
            "job_id": job_id,
            "applied_at": random_timestamp(rng),
            "shortlisted": rng.choice([0, 1])
        }

        applications.append(application)

    return applications


def write_jsonl(file_path, records):
    """Write records as deterministic JSON Lines."""
    with file_path.open(
        "w",
        encoding="utf-8",
        newline="\n"
    ) as file:

        for record in records:
            line = json.dumps(
                record,
                ensure_ascii=False,
                sort_keys=True
            )

            file.write(line + "\n")


def generate_data(seed=42, output_dir=None):
    """Generate all datasets using a fixed random seed."""

    rng = random.Random(seed)

    candidates = generate_candidates(rng)
    jobs = generate_jobs(rng)

    applications = generate_applications(
        rng,
        candidates,
        jobs
    )

    output_path = Path(output_dir or DEFAULT_OUTPUT_DIR)
    output_path.mkdir(parents=True, exist_ok=True)

    write_jsonl(
        output_path / "candidates.jsonl",
        candidates
    )

    write_jsonl(
        output_path / "jobs.jsonl",
        jobs
    )

    write_jsonl(
        output_path / "applications.jsonl",
        applications
    )

    print(f"Output directory: {output_path}")
    print(f"Candidates generated: {len(candidates)}")
    print(f"Jobs generated: {len(jobs)}")
    print(f"Applications generated: {len(applications)}")

    return {
        "candidates": candidates,
        "jobs": jobs,
        "applications": applications
    }


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Generate synthetic resume matching datasets."
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible datasets."
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory where generated datasets will be saved."
    )

    args = parser.parse_args()

    generate_data(
        seed=args.seed,
        output_dir=args.output_dir
    )
