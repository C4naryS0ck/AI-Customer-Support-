from app.ai.agent import write_reply
from app.ai.classifier import classify
from app.ai.rules import CUSTOMER_STEPS, resolve_issue
from app.ai.schemas import Decision, PipelineTrace


def decide(thread: str, has_attachments: bool = False) -> Decision:
    """Run the AI steps for one email thread. The models propose, this function decides."""
    return decide_with_trace(thread, has_attachments).decision


def decide_with_trace(thread: str, has_attachments: bool = False) -> PipelineTrace:
    """Run the production decision flow and return every intermediate model."""
    classification = classify(thread)
    answer = None
    issue_step = None

    def escalate(reason: str, proposed_action: str | None = None) -> Decision:
        return Decision(
            action="escalate",
            section=classification.section,
            reply=classification.acknowledgement,
            reason=reason,
            proposed_action=proposed_action,
        )

    if has_attachments:
        decision = escalate("The email has attachments")
        return PipelineTrace(
            classification=classification,
            answer=answer,
            issue_step=issue_step,
            decision=decision,
        )
    if classification.needs_human:
        decision = escalate(classification.reason)
        return PipelineTrace(
            classification=classification,
            answer=answer,
            issue_step=issue_step,
            decision=decision,
        )

    answer = write_reply(thread, classification.section)
    if answer.action == "escalate":
        decision = escalate(answer.reasoning)
        return PipelineTrace(
            classification=classification,
            answer=answer,
            issue_step=issue_step,
            decision=decision,
        )
    if not answer.enough_information:
        decision = escalate("The knowledge base does not answer this")
        return PipelineTrace(
            classification=classification,
            answer=answer,
            issue_step=issue_step,
            decision=decision,
        )
    if answer.issue:
        issue_step = resolve_issue(answer.issue)
        if issue_step not in CUSTOMER_STEPS:
            decision = escalate(f"Next step: {issue_step}", proposed_action=issue_step)
            return PipelineTrace(
                classification=classification,
                answer=answer,
                issue_step=issue_step,
                decision=decision,
            )
    if answer.promises_an_action:
        decision = escalate("The reply promises an action")
        return PipelineTrace(
            classification=classification,
            answer=answer,
            issue_step=issue_step,
            decision=decision,
        )

    decision = Decision(
        action="reply",
        section=classification.section,
        reply=answer.reply,
        reason=answer.reasoning,
    )
    return PipelineTrace(
        classification=classification,
        answer=answer,
        issue_step=issue_step,
        decision=decision,
    )