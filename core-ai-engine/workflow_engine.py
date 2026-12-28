import os
import re
from pathlib import Path
from typing import Dict, List, Tuple
import requests

from config import EngineConfig


class WorkflowEngine:
    def __init__(self, config: EngineConfig):
        self.config = config
        self.history: List[Dict[str, str]] = []
        self.knowledge_chunks = self._load_knowledge(config.knowledge_files)

    def _load_knowledge(self, files: List[str]) -> List[str]:
        chunks: List[str] = []
        for file_path in files:
            path = Path(file_path)
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            parts = [p.strip() for p in re.split(r"\n\s*\n+", text) if p.strip()]
            chunks.extend(parts)
        return chunks

    def retrieve_context(self, query: str) -> str:
        if not self.knowledge_chunks:
            return ""
        query_words = {w for w in re.findall(r"\w+", query.lower()) if len(w) > 2}
        scored: List[Tuple[int, str]] = []
        for chunk in self.knowledge_chunks:
            chunk_words = set(re.findall(r"\w+", chunk.lower()))
            score = len(query_words & chunk_words)
            if score > 0:
                scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        top_chunks = [chunk for _, chunk in scored[: self.config.top_k]]
        return "\n---\n".join(top_chunks)

    def classify_query(self, query: str) -> str:
        q = query.strip().lower()
        greetings = {"مرحبا", "اهلا", "السلام عليكم", "hi", "hello", "hey", "كيفك"}
        if q in greetings or len(q) <= 3:
            return "chitchat"

        kb_keywords = {"ملف", "مرجع", "تاريخ", "دليل", "قاعدة", "نص", "بحسب", "وثيقة"}
        if any(k in q for k in kb_keywords) and self.knowledge_chunks:
            return "kb_query"

        return "direct_task"

    def _call_llm(self, messages: List[Dict[str, str]], temperature: float) -> str:
        api_key = os.getenv(self.config.api_key_env, "").strip()
        if not api_key:
            return (
                f"[تنبيه إعداد] لم يتم العثور على مفتاح البيئة {self.config.api_key_env}. "
                "أضفه قبل التشغيل الفعلي."
            )

        url = f"{self.config.api_base_url.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.config.model_name,
            "messages": messages,
            "temperature": temperature,
        }
        response = requests.post(url, headers=headers, json=payload, timeout=45)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    def run(self, query: str, mode: str = "balanced") -> Dict[str, str]:
        route = self.classify_query(query)

        if route == "chitchat":
            reply = f"أهلاً بك في {self.config.bot_name}. كيف يمكنني مساعدتك اليوم؟"
            return {"route": route, "answer": reply}

        context = self.retrieve_context(query) if route == "kb_query" else ""

        system_prompt = (
            f"{self.config.domain_role}\n"
            f"وضع الإجابة المطلوب: {mode}.\n"
            "إذا وُجد سياق من قاعدة المعرفة، اعتمد عليه أولاً واذكر حدود المعلومة بوضوح."
        )

        messages: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
        messages.extend(self.history[-6:])

        user_content = query
        if context:
            user_content = f"السؤال:\n{query}\n\nالمراجع المسترجعة:\n{context}"

        messages.append({"role": "user", "content": user_content})

        answer = self._call_llm(messages, temperature=self.config.temperature)

        self.history.append({"role": "user", "content": query})
        self.history.append({"role": "assistant", "content": answer})

        return {"route": route, "answer": answer}