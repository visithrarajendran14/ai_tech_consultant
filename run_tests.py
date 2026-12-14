from task1_knowledge_brain import KnowledgeBrain
from task2_inbox_agent import InboxAgent
from task3_sow_agent import SOWOrchestrator


def run_all_tests():
    outputs = []
    brain = KnowledgeBrain()
    inbox = InboxAgent()
    sow_orch = SOWOrchestrator()

    kb_queries = [
        "What is the Growth plan price?",
        "How much discount for annual billing?",
        "What is the API rate limit on Growth?",
        "Do you offer HIPAA BAA on Starter?",
        "What is the refund policy for annual plans?",
        "How are webhooks verified?",
        "Do you support on-premise bare-metal installation?"
    ]

    outputs.append("=== TASK 1: KNOWLEDGE BRAIN TESTS ===")
    for i, q in enumerate(kb_queries, 1):
        res = brain.ask(q)
        outputs.append(f"[T1-{i}] Q: {q}\n  Answer: {res.answer}\n  Sources: {res.sources} | Handoff: {res.needs_human_handoff}\n")

    emails = [
        ("Priya", "Enterprise Pricing", "Can you share Enterprise plan pricing and SSO details?"),
        ("Karthik", "Refund $600 request", "We want a refund $600 for unused seats."),
        ("Meena", "GDPR Deletion", "Please process an immediate GDPR deletion request for our account."),
        ("Ravi", "Webhook Header", "Which header is used for webhook signature verification?"),
        ("Divya", "Unknown Feature", "Does CloudNine integrate with SAP Mainframe 1998?"),
        ("Suresh", "Starter Users", "How many users are included in Starter?"),
        ("Anitha", "Legal Notice", "Our legal team has a question about custom contract terms.")
    ]

    outputs.append("=== TASK 2: INBOX AGENT TESTS ===")
    for i, (sender, subj, body) in enumerate(emails, 1):
        draft = inbox.process_email(sender, subj, body)
        outputs.append(f"[T2-{i}] From: {sender} | Subject: {subj}\n  Escalate: {draft.escalate_to_human} ({draft.escalation_reason})\n  Reply: {draft.draft_reply}\n")

    inbox.record_human_feedback(
        original_email="Enterprise pricing?",
        ai_draft="Enterprise starts at $799.",
        human_final="Enterprise starts at $799/month with dedicated SLA [KB-01].",
        new_rule="Mention dedicated SLA whenever Enterprise plan is discussed."
    )
    outputs.append("[T2-LEARN] Recorded human feedback and updated learned_rules.\n")

    sow_cases = [
        ("Alpha Retail", "- Build help center bot\n- Email triage\n- Launch in 2 weeks\n- Budget $2500"),
        ("Beta Logistics", "- Automate quote emails\n- Custom CRM sync"),
        ("Gamma Health", "- HIPAA compliant intake\n- Enterprise SSO setup\n- Budget $5000"),
        ("Delta Edu", "- Student FAQ bot\n- Weekly KB updates\n- Launch in 10 days"),
        ("Epsilon Fin", "- Invoice triage\n- Escalation routing"),
        ("Zeta Media", "- Creator onboarding SOW generator\n- Budget $3000")
    ]

    outputs.append("=== TASK 3: SCOPE OF WORK TESTS ===")
    for i, (client, notes) in enumerate(sow_cases, 1):
        intake = sow_orch.intake_agent(notes)
        sow = sow_orch.planner_agent(client, intake)
        sow_updated = sow_orch.apply_change_request(sow, "Include post-launch 1-hour team training")
        outputs.append(f"[T3-{i}] Client: {client} | v1.0 Cost: ${sow.total_cost_usd} -> {sow_updated.version} Cost: ${sow_updated.total_cost_usd} | Open Qs: {sow.open_questions}\n")

    report = "\n".join(outputs)
    with open("test_out.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print("Saved 21 test runs to test_out.txt")


if _name_ == "_main_":
    run_all_tests()