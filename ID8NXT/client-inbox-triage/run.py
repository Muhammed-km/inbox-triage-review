"""Build a privacy-safe inbox triage report from the supplied JSON input."""
from pathlib import Path

from triage.pipeline import run


ROOT = Path(__file__).resolve().parent


if __name__ == "__main__":
    results = run(ROOT / "data" / "client-inbox.json", ROOT / "out")
    print(f"Triaged {len(results)} messages. Reports written to {ROOT / 'out'}")
