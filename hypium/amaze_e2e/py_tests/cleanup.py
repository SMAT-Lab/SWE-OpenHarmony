# Auto-generated cleanup hooks for Amaze GPT-5.5 Hypium tests.
from __future__ import annotations

from helpers import force_stop, hdc_shell


def cleanup() -> None:
    force_stop()
    hdc_shell("rm -rf /storage/emulated/0/A2H_*", timeout=10)
