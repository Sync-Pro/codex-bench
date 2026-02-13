import asyncio
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from backend.app.db.session import SessionLocal, get_db
from backend.app.models.entities import TestRun, TestResult
from backend.app.schemas.run import CreateRunRequest
from backend.app.services.orchestrator import RunOrchestrator
from backend.app.utils.exporters import export_json, export_csv

router = APIRouter(prefix="/api")
orchestrator = RunOrchestrator()


async def _execute_run(run_id: int):
    db = SessionLocal()
    try:
        run = db.get(TestRun, run_id)
        if run:
            await orchestrator.execute(db, run)
    finally:
        db.close()


@router.post('/runs')
async def create_run(payload: CreateRunRequest, db: Session = Depends(get_db)):
    run = TestRun(status="pending", model_targets=[t.model_dump() for t in payload.model_targets], config=payload.config.model_dump())
    db.add(run)
    db.commit()
    db.refresh(run)
    asyncio.create_task(_execute_run(run.id))
    return {"id": run.id, "status": run.status}


@router.get('/runs')
def list_runs(db: Session = Depends(get_db)):
    return db.query(TestRun).order_by(TestRun.created_at.desc()).all()


@router.get('/runs/{run_id}')
def run_detail(run_id: int, db: Session = Depends(get_db)):
    run = db.get(TestRun, run_id)
    if not run:
        raise HTTPException(404, "run not found")
    results = db.query(TestResult).filter(TestResult.run_id == run_id).all()
    return {"run": run, "results": results}


@router.get('/runs/{run_id}/export/json')
def run_export_json(run_id: int, db: Session = Depends(get_db)):
    return Response(export_json(db, run_id), media_type='application/json')


@router.get('/runs/{run_id}/export/csv')
def run_export_csv(run_id: int, db: Session = Depends(get_db)):
    return Response(export_csv(db, run_id), media_type='text/csv')


@router.get('/leaderboard')
def leaderboard(db: Session = Depends(get_db)):
    rows = db.query(TestRun).filter(TestRun.status == 'completed').all()
    return sorted([{'run_id': r.id, 'score': r.aggregate_score or 0} for r in rows], key=lambda x: x['score'], reverse=True)[:20]
