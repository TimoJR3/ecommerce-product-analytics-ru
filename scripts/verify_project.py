import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT_PATH = PROJECT_ROOT / "reports/kpi_snapshot.json"
RAW_DIR = PROJECT_ROOT / "data/raw"
README_PATH = PROJECT_ROOT / "README.md"

REGRESSION_PATHS = [
    ("event_level", "events_cnt"),
    ("event_level", "users_cnt"),
    ("event_level", "view_events_cnt"),
    ("event_level", "cart_events_cnt"),
    ("event_level", "purchase_events_cnt"),
    ("event_level", "event_purchase_to_view_ratio"),
    ("event_level", "event_purchase_to_cart_ratio"),
    ("session_level", "analytical_sessions_cnt"),
    ("session_level", "purchase_sessions_cnt"),
    ("gmv", "gmv"),
]


def run_command(command: list[str]) -> None:
    result = subprocess.run(command, cwd=PROJECT_ROOT, check=False)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def nested_value(data: dict[str, Any], path: tuple[str, str]) -> Any:
    return data[path[0]][path[1]]


def assert_snapshot_regression(
    expected: dict[str, Any],
    actual: dict[str, Any],
) -> None:
    mismatches = []
    for path in REGRESSION_PATHS:
        expected_value = nested_value(expected, path)
        actual_value = nested_value(actual, path)
        if isinstance(expected_value, float):
            matches = abs(expected_value - actual_value) <= 1e-9 * max(
                1.0,
                abs(expected_value),
            )
        else:
            matches = expected_value == actual_value
        if not matches:
            mismatches.append(f"{'.'.join(path)}: {expected_value} != {actual_value}")
    if mismatches:
        raise AssertionError("Full-data regression failed:\n" + "\n".join(mismatches))


def assert_no_tracked_data() -> None:
    result = subprocess.run(
        ["git", "ls-files", "data/raw", "data/processed", "data/marts"],
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    tracked_existing = [
        path
        for path in result.stdout.splitlines()
        if (PROJECT_ROOT / path).exists()
    ]
    if tracked_existing:
        raise AssertionError(
            "Tracked data artifacts found:\n" + "\n".join(tracked_existing)
        )


def assert_readme_links() -> None:
    markdown = README_PATH.read_text(encoding="utf-8")
    targets = re.findall(r"!?\[[^\]]*]\(([^)]+)\)", markdown)
    missing = []
    for target in targets:
        normalized = target.strip("<>").split("#", maxsplit=1)[0]
        if not normalized or normalized.startswith(("http://", "https://", "mailto:")):
            continue
        if not (PROJECT_ROOT / normalized).exists():
            missing.append(normalized)
    if missing:
        raise AssertionError(f"Broken local README links: {', '.join(sorted(missing))}")


def assert_notebooks_have_no_saved_errors() -> None:
    import nbformat

    for path in sorted((PROJECT_ROOT / "notebooks").glob("*.ipynb")):
        notebook = nbformat.read(path, as_version=4)
        errors = [
            output
            for cell in notebook.cells
            for output in cell.get("outputs", [])
            if output.get("output_type") == "error"
        ]
        if errors:
            raise AssertionError(f"Saved notebook errors found: {path.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify project calculations and code.")
    parser.add_argument(
        "--with-data",
        action="store_true",
        help="Rebuild all full-data artifacts and compare them with the committed snapshot.",
    )
    parser.add_argument(
        "--skip-notebooks",
        action="store_true",
        help="Skip notebook execution during the full-data check.",
    )
    args = parser.parse_args()

    run_command([sys.executable, "-m", "ruff", "check", "."])
    run_command([sys.executable, "-m", "pytest", "-q"])
    assert_no_tracked_data()
    assert_readme_links()
    assert_notebooks_have_no_saved_errors()

    if not args.with_data:
        return

    raw_files = sorted(RAW_DIR.glob("*.csv"))
    if len(raw_files) != 5:
        raise FileNotFoundError(
            "Full-data check requires five monthly CSV files in data/raw/."
        )
    expected = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    run_command([sys.executable, "scripts/build_project.py"])
    actual = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    assert_snapshot_regression(expected, actual)
    if not args.skip_notebooks:
        run_command([sys.executable, "scripts/execute_notebooks.py"])


if __name__ == "__main__":
    main()
