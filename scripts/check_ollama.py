from manthan.config import Config
from manthan.ollama_client import OllamaClient

c = Config()
client = OllamaClient(c.ollama_base_url, c.ollama_model)
reachable = client.check_health()
available = client.model_available() if reachable else False
print(f"Ollama at {c.ollama_base_url}: {'OK' if reachable else 'UNREACHABLE'}")
print(f"Model {c.ollama_model}: {'available' if available else 'NOT FOUND'}")
