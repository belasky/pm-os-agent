"""Prompts for Cortex: the operator instructions (CORTEX_SYSTEM) and the independent
critic checks (CRITIC_SYSTEM) the agent loop uses.

The instructions themselves live as readable Markdown in `instructions/`:
    instructions/cortex.md   what Cortex does, its two phases, its rules
    instructions/critic.md   what the independent critic checks
Edit those files (or ask your coding agent to). This module only loads them, so the
rest of the code keeps importing CORTEX_SYSTEM and CRITIC_SYSTEM as before.

These are STARTERS. Module by module you will tighten them to match your own
agent-line map (M1), loop spec (M2), and bounds (M5). That editing is the point.
"""

from pathlib import Path

_DIR = Path(__file__).parent / "instructions"

CORTEX_SYSTEM = (_DIR / "cortex.md").read_text(encoding="utf-8")
CRITIC_SYSTEM = (_DIR / "critic.md").read_text(encoding="utf-8")
