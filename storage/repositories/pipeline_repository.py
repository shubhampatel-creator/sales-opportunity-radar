
from sqlalchemy.orm import Session

from storage.models import PipelineRun


class PipelineRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, run: PipelineRun) -> PipelineRun:
        self.db.add(run)
        self.db.flush()
        return run

    def get_by_id(self, run_id: str) -> PipelineRun | None:
        return self.db.get(PipelineRun, run_id)

    def update(self, run: PipelineRun) -> PipelineRun:
        self.db.flush()
        return run
