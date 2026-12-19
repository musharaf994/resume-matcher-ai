
import json
import sys
from pathlib import Path

# Allow Python to locate the matcher package
sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from matcher.data_gen import generate_data


def test_dataset_sizes(tmp_path):
    """Check that the generator creates the required record counts."""

    data = generate_data(
        seed=42,
        output_dir=tmp_path
    )

    assert len(data["candidates"]) == 300
    assert len(data["jobs"]) == 60
    assert len(data["applications"]) == 1200


def test_reproducibility(tmp_path):
    """Check that two runs produce byte-identical files."""

    run1 = tmp_path / "run1"
    run2 = tmp_path / "run2"

    generate_data(seed=42, output_dir=run1)
    generate_data(seed=42, output_dir=run2)

    filenames = [
        "candidates.jsonl",
        "jobs.jsonl",
        "applications.jsonl"
    ]

    for filename in filenames:
        file1 = (run1 / filename).read_bytes()
        file2 = (run2 / filename).read_bytes()

        assert file1 == file2


def test_candidate_fields(tmp_path):
    """Check required candidate fields."""

    data = generate_data(seed=42, output_dir=tmp_path)

    required_fields = {
        "candidate_id",
        "city",
        "years_exp",
        "raw_skills",
        "resume_text"
    }

    for candidate in data["candidates"]:
        assert required_fields.issubset(candidate.keys())


def test_job_fields(tmp_path):
    """Check required job fields."""

    data = generate_data(seed=42, output_dir=tmp_path)

    required_fields = {
        "job_id",
        "title",
        "required_skills",
        "preferred_skills",
        "created_at"
    }

    for job in data["jobs"]:
        assert required_fields.issubset(job.keys())


def test_application_fields_and_references(tmp_path):
    """Check application fields and valid candidate/job references."""

    data = generate_data(seed=42, output_dir=tmp_path)

    candidate_ids = {
        candidate["candidate_id"]
        for candidate in data["candidates"]
    }

    job_ids = {
        job["job_id"]
        for job in data["jobs"]
    }

    for application in data["applications"]:
        assert application["candidate_id"] in candidate_ids
        assert application["job_id"] in job_ids
        assert application["shortlisted"] in (0, 1)


def test_jsonl_validity(tmp_path):
    """Check that all generated JSONL files contain valid JSON."""

    generate_data(seed=42, output_dir=tmp_path)

    filenames = [
        "candidates.jsonl",
        "jobs.jsonl",
        "applications.jsonl"
    ]

    for filename in filenames:
        path = tmp_path / filename

        with path.open(encoding="utf-8") as file:
            records = [
                json.loads(line)
                for line in file
            ]

        assert len(records) > 0
