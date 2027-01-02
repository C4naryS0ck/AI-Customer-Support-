"""Run one customer question through the AI pipeline without sending email."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.ai.decide import decide_with_trace
from app.ai.schemas import PipelineTrace


QUESTION = "Panel 4 of my HP-S3 is cracked. Order 112-4839201-5528341."


def run_pipeline(question: str | None = None) -> PipelineTrace:
    """Run the production AI decision flow and return its complete trace."""
    selected_question = QUESTION if question is None else question
    if not selected_question.strip():
        raise ValueError("question cannot be empty")
    return decide_with_trace(selected_question, has_attachments=False)


def show_pipeline(question: str | None = None) -> None:
    """Print the complete pipeline trace as JSON."""
    trace = run_pipeline(question)
    print(trace.model_dump_json(indent=2))


if __name__ == "__main__":
    show_pipeline()
