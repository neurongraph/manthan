from __future__ import annotations
import httpx
from loguru import logger


class OllamaError(Exception):
    pass


class OllamaClient:
    def __init__(self, base_url: str, model: str, timeout: float = 120.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._client = httpx.Client(timeout=timeout)

    def check_health(self) -> bool:
        try:
            response = self._client.get(f"{self.base_url}/api/tags", timeout=5.0)
            return response.status_code == 200
        except (httpx.ConnectError, httpx.TimeoutException):
            return False

    def model_available(self) -> bool:
        try:
            response = self._client.get(f"{self.base_url}/api/tags", timeout=5.0)
            if response.status_code != 200:
                return False
            data = response.json()
            return any(
                m.get("name", "").startswith(self.model)
                for m in data.get("models", [])
            )
        except Exception:
            return False

    def generate(self, prompt: str) -> str:
        logger.debug("OLLAMA PROMPT ↓\n{}\nOLLAMA PROMPT END ↑", prompt)
        try:
            response = self._client.post(
                f"{self.base_url}/api/generate",
                json={"model": self.model, "prompt": prompt, "stream": False},
            )
            response.raise_for_status()
            raw = response.json()["response"]
            logger.debug("OLLAMA RESPONSE ↓\n{}\nOLLAMA RESPONSE END ↑", raw)
            return raw
        except httpx.HTTPStatusError as e:
            raise OllamaError(f"Ollama returned {e.response.status_code}") from e
        except httpx.ConnectError as e:
            raise OllamaError(f"Cannot connect to Ollama at {self.base_url}") from e
        except httpx.TimeoutException as e:
            raise OllamaError("Ollama request timed out") from e

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> OllamaClient:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
