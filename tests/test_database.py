import sys
from pathlib import Path

# Allow running this file directly: python tests/test_database.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from storage.database import Base, engine
from storage.models import (
    Company,
    Document,
    Signal,
    Score,
    Feedback,
    PipelineRun,
)

Base.metadata.create_all(bind=engine)

print("Database tables created successfully.")
