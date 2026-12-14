import json
import os
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


class KnowledgeAnswer(BaseModel):
    answer: str
    sources: List[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    needs_human_handoff: bool = False
    handoff_reason: Optional[str] = None


class KnowledgeBrain:
    def _init_(self, kb_path: str = "data/knowledge_base.json"):
        self.kb_path = kb_path
        self.kb_data = self._load_kb()
        self.client = OpenAI() if (OpenAI and os.getenv("OPENAI_API_KEY")) else None

    def _load_kb(self) -> dict:
        with open(self.kb_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def add_or_update_article(self, article_id: str, title: str, category: str, content: str):
        for art in self.kb_data["articles"]:
            if art["id"] == article_id:
                art["title"] = title
                art["category"] = category
                art["content"] = content
                break
        else:
            self.kb_data["articles"].append({
                "id": article_id,
                "title": title,
                "category": category,
                "content": content
            })
        self.kb_data["last_updated"] = datetime.utcnow().strftime("%Y-%m-%d")
        with open(self.kb_path, "w", encoding="utf-8") as f:
            json.dump(self.kb_data, f, indent=2)

    def _find_relevant_articles(self, question: str) -> List[dict]:
        q_words = set(w.lower().strip("?.,!") for w in question.split() if len(w) > 2)
        scored = []
        for art in self.kb_data["articles"]:
            text = f"{art['title']} {art['category']} {art['content']}".lower()
            score = sum(1 for w in q_words if w in text)
            if score > 0:
                scored.append((score, art))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored[:3]]

    def ask(self, question: str) -> KnowledgeAnswer:
        relevant = self._find_relevant_articles(question)
        if not relevant:
            return KnowledgeAnswer(
                answer="I do not have verified information on this topic in the knowledge base. I have created a ticket for our support team.",
                sources=[],
                confidence=0.2,
                needs_human_handoff=True,
                handoff_reason="Question outside documented knowledge base."
            )

        if self.client:
            context = "\n".join([f"[{a['id']}] {a['title']}: {a['content']}" for a in relevant])
            prompt = (
                "You are a strict help-center AI. Answer ONLY using the provided articles. "
                "Never guess or invent prices/policies. If unsure, set needs_human_handoff=true.\n\n"
                f"Articles:\n{context}\n\nQuestion: {question}"
            )
            resp = self.client.beta.chat.completions.parse(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                response_format=KnowledgeAnswer,
                temperature=0.0
            )
            return resp.choices[0].message.parsed

        # Deterministic offline fallback (works without API key)
        top = relevant[0]
        return KnowledgeAnswer(
            answer=f"Based on {top['title']}: {top['content']}",
            sources=[f"{top['id']}: {top['title']}"],
            confidence=0.88,
            needs_human_handoff=False
        )


if _name_ == "_main_":
    brain = KnowledgeBrain()
    res = brain.ask("What is the API rate limit on the Growth plan?")
    print(res.model_dump_json(indent=2))