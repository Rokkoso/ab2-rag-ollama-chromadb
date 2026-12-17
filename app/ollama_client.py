import re

import ollama

from app.config import Settings
from app.prompts import build_prompt

# Algunos modelos (por ejemplo qwen3) razonan antes de responder y, según la versión de
# Ollama, pueden incluir ese razonamiento en el texto. Se elimina para entregar solo la respuesta.
_THINK_BLOCK = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)


def strip_reasoning(text: str) -> str:
    return _THINK_BLOCK.sub("", text).strip()


class OllamaClient:
    def __init__(self, settings: Settings):
        self.client = ollama.Client(host=settings.ollama_base_url)
        self.chat_model = settings.ollama_chat_model
        self.embed_model = settings.ollama_embed_model
        # "false" desactiva el razonamiento (más rápido); "true" lo activa; "auto" no envía el
        # parámetro y deja el comportamiento por defecto del modelo.
        self.think = {"true": True, "false": False}.get(settings.ollama_think.lower())

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        response = self.client.embed(model=self.embed_model, input=texts)
        return response.embeddings

    def answer(self, question: str, context: str) -> str:
        kwargs = {} if self.think is None else {"think": self.think}
        response = self.client.chat(
            model=self.chat_model,
            messages=[{"role": "user", "content": build_prompt(question, context)}],
            options={"temperature": 0.1},
            **kwargs,
        )
        return strip_reasoning(response.message.content or "")

    def is_ready(self) -> bool:
        try:
            self.client.list()
            return True
        except Exception:
            return False
