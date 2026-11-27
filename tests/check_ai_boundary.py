"""Checks for the AI boundary: recorded mode works and the rules stay free of it."""

import subprocess
import sys

from meridian_workbench.ai_client import get_suggestion
from meridian_workbench.config import load_settings
from meridian_workbench.loaders import load_notes

RULES_ONLY = "import sys, meridian_workbench.rules; print('meridian_workbench.ai_client' in sys.modules)"

def rules_load_ai_client():
    """Start a fresh Python, import only the rules, and report whether ai_client came along."""
    result = subprocess.run(
        [sys.executable, "-c", RULES_ONLY], capture_output=True, text=True, check=True
    )
    return result.stdout.strip() == "True"

def run_checks():
    settings = load_settings()
    notes = {n["note_id"]: n for n in load_notes(settings["data_dir"] / "notes.json")}

    suggestion = get_suggestion("N-01", settings)
    assert suggestion["issue_family"] == "ADDRESS_CONFIRMATION"
    assert suggestion["evidence_span"] in notes["N-01"]["text"]

    abstained = get_suggestion("N-02", settings)
    assert abstained["issue_family"] is None
    assert abstained["review_required"] is True

    assert not rules_load_ai_client()
    print("AI boundary checks passed")

if __name__ == "__main__":
    run_checks()
