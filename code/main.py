"""Generate CampaignPilot AI scored output."""

import argparse, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent import generate_all, load_requests

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate evidence-grounded campaign plans."
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Run the 37 sample cases to smoke-test the pipeline.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Run only the first N scored requests for development.",
    )
    args = parser.parse_args()
    requests = (
        load_requests("sample_marketing_requests.csv")
        if args.sample
        else load_requests()
    )
    if args.limit:
        requests = requests[: args.limit]
    target = (
        ROOT / "output.sample.csv"
        if args.sample
        else ROOT / "output.dev.csv" if args.limit else ROOT / "output.csv"
    )
    rows, path = generate_all(requests, output_path=target)
    print(f"Generated {len(rows)} campaign plans: {path}")
    print("Next: python code/evaluation/main.py (for the full output.csv only)")
