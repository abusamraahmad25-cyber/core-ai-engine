from dataclasses import dataclass, field
from typing import List


@dataclass
class EngineConfig:
    bot_name: str = "Core AI Engine"
    domain_role: str = "مساعد تقني ومنظم يعتمد على الأدلة والملفات المرفقة."
    model_name: str = "gpt-4o-mini"
    api_base_url: str = "https://api.openai.com/v1"
    api_key_env: str = "OPENAI_API_KEY"
    knowledge_files: List[str] = field(default_factory=lambda: ["knowledge.md"])
    top_k: int = 4
    temperature: float = 0.2