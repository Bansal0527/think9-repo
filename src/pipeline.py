"""End-to-end pipeline: ingest → classify → cluster → alert."""

from __future__ import annotations

import json
from pathlib import Path

from src.alerter import generate_alerts
from src.classifier import classify_feedback
from src.clusterer import cluster_themes
from src.models import Alert, ClassifiedFeedback, RawFeedback, ThemeCluster
from src.seed import write_seed

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PROCESSED = DATA / "processed"


def load_raw(path: Path | None = None) -> list[RawFeedback]:
    path = path or DATA / "sample_feedback.json"
    if not path.exists():
        write_seed(path)
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [RawFeedback.model_validate(row) for row in raw]


def run_pipeline(use_llm: bool = True) -> dict:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    raw = load_raw()
    classified = classify_feedback(raw, use_llm=use_llm)
    themes = cluster_themes(classified)
    alerts = generate_alerts(classified, themes)

    _write_json(PROCESSED / "classified.json", [c.model_dump(mode="json") for c in classified])
    _write_json(PROCESSED / "themes.json", [t.model_dump(mode="json") for t in themes])
    _write_json(PROCESSED / "alerts.json", [a.model_dump(mode="json") for a in alerts])

    return {
        "raw_count": len(raw),
        "classified": classified,
        "themes": themes,
        "alerts": alerts,
    }


def load_processed() -> tuple[list[ClassifiedFeedback], list[ThemeCluster], list[Alert]]:
    classified_path = PROCESSED / "classified.json"
    if not classified_path.exists():
        result = run_pipeline(use_llm=False)
        return result["classified"], result["themes"], result["alerts"]

    classified = [
        ClassifiedFeedback.model_validate(r)
        for r in json.loads(classified_path.read_text(encoding="utf-8"))
    ]
    themes = [
        ThemeCluster.model_validate(r)
        for r in json.loads((PROCESSED / "themes.json").read_text(encoding="utf-8"))
    ]
    alerts = [
        Alert.model_validate(r)
        for r in json.loads((PROCESSED / "alerts.json").read_text(encoding="utf-8"))
    ]
    return classified, themes, alerts


def save_alerts(alerts: list[Alert]) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    _write_json(PROCESSED / "alerts.json", [a.model_dump(mode="json") for a in alerts])


def _write_json(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


if __name__ == "__main__":
    result = run_pipeline(use_llm=True)
    print(
        f"Pipeline complete: {result['raw_count']} raw → "
        f"{len(result['classified'])} classified → "
        f"{len(result['themes'])} themes → "
        f"{len(result['alerts'])} alerts"
    )
