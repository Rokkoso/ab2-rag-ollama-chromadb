import ollama

from app.config import Settings


class OllamaClient:
    def __init__(self, settings: Settings):
        self.client = ollama.Client(host=settings.ollama_base_url)
        self.chat_model = settings.ollama_chat_model
        self.embed_model = settings.ollama_embed_model

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        response = self.client.embed(model=self.embed_model, input=texts)
        return response.embeddings

    def answer(self, question: str, context: str) -> str:
        from app.prompts import build_prompt

        response = self.client.chat(
            model=self.chat_model,
            messages=[{"role": "user", "content": build_prompt(question, context)}],
            options={"temperature": 0.1},
        )
        return response.message.content.strip()

    def is_ready(self) -> bool:
        try:
            self.client.list()
            return True
        except Exception:
            return False
