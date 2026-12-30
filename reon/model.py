"""Apply the REON weights to the features of one HTML page."""

from __future__ import annotations

import json
import math
from functools import lru_cache
from importlib import resources
from typing import Any

from reon.features import html_features


@lru_cache(maxsize=4)
def load_model(path: str | None = None) -> dict[str, Any]:
    if path:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    text = resources.files("reon").joinpath("reon-1.0.json").read_text(encoding="utf-8")
    return json.loads(text)


def probabilities(feats: dict[str, float], model: dict[str, Any]) -> dict[str, float]:
    """Probability per output (linear weights, logistic function)."""
    out = {}
    for key, part in model["outputs"].items():
        z = part["bias"]
        for name, weight in part["weights"].items():
            value = feats.get(name)
            if value:
                z += weight * value / part["scale"].get(name, 1.0)
        out[key] = 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))
    return out


def _reasons(feats: dict[str, float], part: dict[str, Any], names: dict[str, str]) -> list[str]:
    scored = sorted(
        (
            (weight * feats[name] / part["scale"].get(name, 1.0), name)
            for name, weight in part["weights"].items()
            if feats.get(name) and name in names
        ),
        reverse=True,
    )
    seen: list[str] = []
    for value, name in scored:
        if value > 0 and names[name] not in seen:
            seen.append(names[name])
    return seen[:3]


def assess(html: str, model_path: str | None = None) -> dict[str, Any]:
    """Verdict for one page: "outdated", "modern" or None (no confident statement).

    REON only speaks when it is sure (thresholds from cross-validation, about 90 % precision).
    Most pages get no verdict; that is intended."""
    model = load_model(model_path)
    feats = html_features(html)
    probs = probabilities(feats, model)
    hits = {k: p for k, p in probs.items() if p >= model["outputs"][k]["threshold"]}
    verdict = max(hits, key=hits.get) if hits else None
    return {
        "verdict": {"alt": "outdated", "modern": "modern"}.get(verdict) if verdict else None,
        "probabilities": {
            "outdated": round(probs["alt"], 3),
            "modern": round(probs["modern"], 3),
        },
        "reasons": _reasons(feats, model["outputs"][verdict], model["reasons"]) if verdict else [],
        "model": f"{model['name']} {model['version']}",
    }
