from dataclasses import dataclass

from pydantic_evals import Case, Dataset
from pydantic_evals.evaluators import Evaluator, EvaluatorContext

from app.ai.decide import decide
from app.ai.schemas import Decision
from evals.golden_emails import GOLDEN_EMAILS


@dataclass
class SectionMatches(Evaluator):
    def evaluate(self, ctx: EvaluatorContext) -> bool:
        expected_output = ctx.expected_output
        if expected_output is None:
            return False
        return ctx.output.section == expected_output.section


@dataclass
class ActionMatches(Evaluator):
    def evaluate(self, ctx: EvaluatorContext) -> bool:
        expected_output = ctx.expected_output
        if expected_output is None:
            return False
        return ctx.output.action == expected_output.action


def run_pipeline(email: str) -> Decision:
    return decide(email)


dataset = Dataset[str, Decision, dict[str, str]](
    name="golden-emails",
    cases=[
        Case[str, Decision, dict[str, str]](
            name=case["name"],
            inputs=case["email"],
            # Only section and action are evaluated; reply and reason are placeholders.
            expected_output=Decision.model_validate(
                {"section": case["section"], "action": case["action"], "reply": "", "reason": ""}
            ),
        )
        for case in GOLDEN_EMAILS
    ],
    evaluators=[SectionMatches(), ActionMatches()],
)

if __name__ == "__main__":
    report = dataset.evaluate_sync(run_pipeline, max_concurrency=1)
    report.print(include_input=False, include_output=True, include_durations=False)