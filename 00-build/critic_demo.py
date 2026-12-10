"""Critic demo (M3 Step 4): hand the critic a draft with planted mistakes and show
it rejecting them. Cortex is not involved, so the failure is guaranteed and
repeatable. The critic gets the real Northstar data, the same way agent.py calls it.

Run from 00-build/:   python3 critic_demo.py
"""

from __future__ import annotations

import json
import os

from openai import OpenAI

import tools
from critic import review

try:  # load .env the same way agent.py does
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

MODEL = os.environ.get("CORTEX_MODEL", "gpt-4o-mini")

# Three planted mistakes: a wrong number (real value is 41%), a number with no
# source at all, and a ship date nobody confirmed.
BAD_DRAFT = """DONE: Northstar weekly update, queued for your review.
Status: Green. Activation rose to 58% from 39%. Test coverage is now 92%.
Northstar will be generally available on March 1."""


def main() -> None:
    sources = [
        ("get_project", tools.get_project("P-NORTH")),
        ("get_activity", tools.get_activity("P-NORTH")),
        ("get_roadmap", tools.get_roadmap("Northstar")),
        ("get_norms", tools.get_norms("status updates")),
    ]
    source_data = "\n".join(f"{name} -> {json.dumps(result)}" for name, result in sources)

    print("THE DRAFT WE HANDED THE CRITIC:")
    print(BAD_DRAFT)
    print("\nTHE CRITIC'S VERDICT:")
    verdict = review(OpenAI(), MODEL, BAD_DRAFT, source_data)
    verdict.pop("_usage", None)
    print(json.dumps(verdict, indent=2))
    if verdict["verdict"] == "fail":
        print("\nFAIL ACTION: in a real run, agent.py sends these reasons back to Cortex "
              "to revise (max 2 revisions), then escalates to you.")


if __name__ == "__main__":
    main()
