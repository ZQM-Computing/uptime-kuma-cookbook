#!/usr/bin/env python3
"""Flatten an Uptime Kuma monitor heartbeat into an up/down record.

Offline pattern from the ZQM Computing cookbook series. Uses bundled sample
data only: no credentials, network calls, or upstream tool binaries.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any

SAMPLE: Any = {"id":3,"name":"site","status":1,"heartbeat":"2026-04-05T06:07:08Z"}


def pattern(data: Any) -> dict:
    """Return a flat, JSON-serializable record from the sample input."""
    return {"id": data.get("id", 0), "name": data.get("name", ""), "up": data.get("status") == 1, "last_check": data.get("heartbeat", "")}


if __name__ == "__main__":
    print(json.dumps(pattern(SAMPLE), indent=2, sort_keys=True))
