import json
import os
from typing import List, Optional
from pydantic import BaseModel
from task1_knowledge_brain import KnowledgeBrain


class EmailDraft(BaseModel):
    category: str
    draft_reply: str
    sources_used: List[str]
    escalate_to_human: bool
    escalation_reason: Optional[str] = None
    applied_learned_rules: List[str]


class InboxAgent:
    SENSITIVE_KEYWORDS = ["lawsuit", "legal", "gdpr deletion", "breach", "custom contract", "refund $"]

    def _init_(self, memory_path: str = "data/feedback_memory.json"):
        self.brain = KnowledgeBrain()
        self.memory_path = memory_path
        self.memory = self._load_memory()

    def _load_memory(self) -> dict:
        if not os.path.exists(self.memory_path):
            os.makedirs(os.path.dirname(self.memory_path), exist_ok=True)
            data = {
                "learned_rules": [
                    "Always include exact article IDs when quoting pricing or API limits.",
                    "Keep replies concise, polite, and under 120 words."
                ],
                "approved_examples": []
            }
            with open(self.memory_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            return data
        with open(self.memory_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def record_human_feedback(self, original_email: str, ai_draft: str, human_final: str, new_rule: Optional[str] = None):
        """Self-improvement loop: stores human edits and adds new style/policy rules."""
        self.memory["approved_examples"].append({
            "email": original_email,
            "ai_draft": ai_draft,
            "human_final": human_final
        })
        if new_rule and new_rule not in self.memory["learned_rules"]:
            self.memory["learned_rules"].append(new_rule)
        with open(self.memory_path, "w", encoding="utf-8") as f:
            json.dump(self.memory, f, indent=2)

    def process_email(self, sender: str, subject: str, body: str) -> EmailDraft:
        full_text = f"{subject} {body}".lower()

        # Guardrail: Escalate high-risk / legal / large refund emails immediately
        for kw in self.SENSITIVE_KEYWORDS:
            if kw in full_text:
                return EmailDraft(
                    category="Escalation / High-Risk",
                    draft_reply=f"Hi {sender},\n\nThank you for reaching out. I have routed your request to our senior account specialist so we can review the details carefully. You will receive a response within 4 business hours.\n\nBest regards,\nCloudNine Support",
                    sources_used=[],
                    escalate_to_human=True,
                    escalation_reason=f"Triggered safety keyword: '{kw}'",
                    applied_learned_rules=self.memory["learned_rules"]
                )

        kb_res = self.brain.ask(f"{subject} {body}")
        if kb_res.needs_human_handoff:
            return EmailDraft(
                category="Unknown / Needs Human",
                draft_reply=f"Hi {sender},\n\nThanks for contacting us. I am checking this with our product team to give you an exact answer and will follow up shortly.\n\nBest,\nCloudNine Support",
                sources_used=kb_res.sources,
                escalate_to_human=True,
                escalation_reason=kb_res.handoff_reason,
                applied_learned_rules=self.memory["learned_rules"]
            )

        reply = (
            f"Hi {sender},\n\n"
            f"Thanks for reaching out about '{subject}'.\n\n"
            f"{kb_res.answer}\n\n"
            f"Reference: {', '.join(kb_res.sources)}\n\n"
            f"Let me know if you need help getting started!\n\nBest,\nCloudNine Support"
        )
        return EmailDraft(
            category="Standard Inquiry",
            draft_reply=reply,
            sources_used=kb_res.sources,
            escalate_to_human=False,
            applied_learned_rules=self.memory["learned_rules"]
        )


if _name_ == "_main_":
    agent = InboxAgent()
    draft = agent.process_email("Arun", "Growth Plan API Limits", "Hi, how many API requests per minute do we get on Growth?")
    print(draft.model_dump_json(indent=2))