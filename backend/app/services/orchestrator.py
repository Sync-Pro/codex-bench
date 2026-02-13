import asyncio
import json
import random
from pathlib import Path
from sqlalchemy.orm import Session

from backend.app.automation.browser_runner import BrowserAutomationEngine
from backend.app.evaluation.scoring import ScoringEngine
from backend.app.models.entities import TestCase, TestRun, TestResult


class RunOrchestrator:
    def __init__(self):
        self.browser = BrowserAutomationEngine()
        self.scorer = ScoringEngine()

    async def execute(self, db: Session, run: TestRun):
        run.status = "running"
        db.commit()

        tests = self._load_tests(db, run.config)
        sem = asyncio.Semaphore(run.config.get("parallelism", 2))
        tasks = [self._single(db, run, target, test, sem) for target in run.model_targets for test in tests]
        await asyncio.gather(*tasks)

        rows = db.query(TestResult).filter(TestResult.run_id == run.id).all()
        agg, ci = self.scorer.aggregate([(db.get(TestCase, r.test_case_id).category, r.score) for r in rows])
        run.aggregate_score = round(agg, 2)
        run.status = "completed"
        run.config = {**run.config, "confidence_interval_95": ci}
        db.commit()

    async def _single(self, db: Session, run: TestRun, target: dict, test: TestCase, sem: asyncio.Semaphore):
        async with sem:
            result = await self.browser.run_prompt(target, test.prompt)
            bundle = self.scorer.score_response(test.category, result.response_text, test.ground_truth, test.rubric)
            db.add(
                TestResult(
                    run_id=run.id,
                    test_case_id=test.id,
                    model_name=target["name"],
                    response_text=result.response_text,
                    score=bundle.score,
                    confidence=bundle.confidence,
                    latency_ms=result.latency_ms,
                    ttfb_ms=result.ttfb_ms,
                    tokens_per_sec=result.tokens_per_sec,
                    evidence={"screenshot": result.screenshot_path, "notes": bundle.notes},
                )
            )
            db.commit()

    def _load_tests(self, db: Session, cfg: dict) -> list[TestCase]:
        cases = json.loads(Path("data/test_suite.json").read_text())
        filtered = [
            c for c in cases
            if (not cfg.get("categories") or c["category"] in cfg["categories"])
            and (not cfg.get("difficulties") or c["difficulty"] in cfg["difficulties"])
        ]
        if cfg.get("randomize", True):
            random.shuffle(filtered)

        selected = filtered[: cfg.get("limit", 20)]
        persisted = []
        for c in selected:
            row = db.query(TestCase).filter(TestCase.external_id == c["external_id"]).first()
            if not row:
                row = TestCase(**c)
                db.add(row)
                db.commit()
                db.refresh(row)
            persisted.append(row)
        return persisted
