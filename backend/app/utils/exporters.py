import csv
import io
import json
from sqlalchemy.orm import Session

from backend.app.models.entities import TestResult


def export_json(db: Session, run_id: int) -> str:
    rows = db.query(TestResult).filter(TestResult.run_id == run_id).all()
    return json.dumps([
        {
            "model": r.model_name,
            "score": r.score,
            "latency_ms": r.latency_ms,
            "ttfb_ms": r.ttfb_ms,
            "tokens_per_sec": r.tokens_per_sec,
        }
        for r in rows
    ], indent=2)


def export_csv(db: Session, run_id: int) -> str:
    rows = db.query(TestResult).filter(TestResult.run_id == run_id).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["model", "score", "latency_ms", "ttfb_ms", "tokens_per_sec"])
    for r in rows:
        writer.writerow([r.model_name, r.score, r.latency_ms, r.ttfb_ms, r.tokens_per_sec])
    return buf.getvalue()
