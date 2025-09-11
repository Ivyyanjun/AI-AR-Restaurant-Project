from __future__ import annotations

from typing import Any, Dict, List


def get_fallback_dataset(limit: int | None = None) -> List[Dict[str, Any]]:
    sample = [
        {
            "id": 1,
            "name": "Alice",
            "role": "Agent",
            "score": 0.98,
        },
        {
            "id": 2,
            "name": "Bob",
            "role": "Supervisor",
            "score": 0.91,
        },
        {
            "id": 3,
            "name": "Charlie",
            "role": "Analyst",
            "score": 0.87,
        },
    ]

    if limit is None:
        return sample

    return sample[: max(0, int(limit))]