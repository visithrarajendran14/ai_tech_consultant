from typing import List, Optional
from pydantic import BaseModel
from task1_knowledge_brain import KnowledgeBrain


class SOWMilestone(BaseModel):
    phase: str
    deliverable: str
    timeline_days: int
    cost_usd: float


class ScopeOfWork(BaseModel):
    version: str
    client_name: str
    project_summary: str
    in_scope: List[str]
    out_of_scope: List[str]
    milestones: List[SOWMilestone]
    total_cost_usd: float
    open_questions: List[str]
    needs_human_approval: bool


class SOWOrchestrator:
    """Multi-step agent team: Intake Analyzer -> Scope Planner -> Risk/Pricing Reviewer."""

    def _init_(self):
        self.brain = KnowledgeBrain()

    def intake_agent(self, raw_notes: str) -> dict:
        lines = [line.strip("-• ").strip() for line in raw_notes.splitlines() if line.strip()]
        unclear = []
        if "deadline" not in raw_notes.lower() and "week" not in raw_notes.lower():
            unclear.append("Target launch date is not specified.")
        if "budget" not in raw_notes.lower() and "$" not in raw_notes:
            unclear.append("Client budget ceiling not confirmed.")
        return {"requirements": lines, "unclear_items": unclear}

    def planner_agent(self, client_name: str, intake_data: dict, version: str = "v1.0") -> ScopeOfWork:
        reqs = intake_data["requirements"]
        milestones = [
            SOWMilestone(phase="Phase 1", deliverable="Discovery, KB Setup & Architecture", timeline_days=3, cost_usd=600.0),
            SOWMilestone(phase="Phase 2", deliverable="Core AI Workflow & Integration Build", timeline_days=5, cost_usd=1200.0),
            SOWMilestone(phase="Phase 3", deliverable="QA Testing, Guardrails & Handoff", timeline_days=2, cost_usd=400.0),
        ]
        total = sum(m.cost_usd for m in milestones)
        return ScopeOfWork(
            version=version,
            client_name=client_name,
            project_summary=f"AI automation implementation for {client_name} covering {len(reqs)} core requirements.",
            in_scope=reqs if reqs else ["Standard AI setup"],
            out_of_scope=["24/7 live phone support", "Custom ERP core database rewrite", "Post-launch retainers unless agreed"],
            milestones=milestones,
            total_cost_usd=total,
            open_questions=intake_data["unclear_items"],
            needs_human_approval=True
        )

    def apply_change_request(self, current_sow: ScopeOfWork, change_note: str) -> ScopeOfWork:
        major, minor = current_sow.version.lstrip("v").split(".")
        next_version = f"v{major}.{int(minor) + 1}"

        updated_scope = list(current_sow.in_scope) + [f"[CHANGE REQUEST] {change_note}"]
        updated_milestones = list(current_sow.milestones) + [
            SOWMilestone(
                phase=f"Phase {len(current_sow.milestones) + 1}",
                deliverable=f"Change Request: {change_note}",
                timeline_days=2,
                cost_usd=350.0
            )
        ]
        return ScopeOfWork(
            version=next_version,
            client_name=current_sow.client_name,
            project_summary=current_sow.project_summary,
            in_scope=updated_scope,
            out_of_scope=current_sow.out_of_scope,
            milestones=updated_milestones,
            total_cost_usd=sum(m.cost_usd for m in updated_milestones),
            open_questions=current_sow.open_questions,
            needs_human_approval=True
        )


if _name_ == "_main_":
    orch = SOWOrchestrator()
    intake = orch.intake_agent("- Automate client support inbox\n- Sync pricing from KB\n- Target launch in 2 weeks")
    sow_v1 = orch.planner_agent("Acme Corp", intake)
    print("SOW v1.0:\n", sow_v1.model_dump_json(indent=2))
    sow_v1_1 = orch.apply_change_request(sow_v1, "Add Slack alert for high-value leads")
    print("\nSOW v1.1:\n", sow_v1_1.model_dump_json(indent=2))