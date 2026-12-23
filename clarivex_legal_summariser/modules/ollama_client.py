"""Localhost-only Ollama REST client for offline LLM inference."""

import logging
from urllib.parse import urlparse

import requests

logger = logging.getLogger(__name__)

DEFAULT_BASE_URL = "http://127.0.0.1:11434"
DEFAULT_TIMEOUT_SECONDS = 180
ALLOWED_LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}


class OllamaError(RuntimeError):
    """Raised when Ollama is unreachable, missing a model, or returns invalid output."""


def _validate_local_url(base_url: str) -> str:
    """Block any non-localhost endpoint so contract data never leaves the machine."""
    parsed = urlparse(base_url)
    if parsed.scheme != "http" or parsed.hostname not in ALLOWED_LOCAL_HOSTS:
        raise ValueError(
            f"Refusing non-local Ollama URL '{base_url}'. "
            "Only localhost / 127.0.0.1 endpoints are allowed for confidentiality."
        )
    return base_url.rstrip("/")


class OllamaClient:
    """Simple HTTP client communicating exclusively with a local Ollama server."""

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        self.base_url = _validate_local_url(base_url)
        self.timeout_seconds = timeout_seconds
        self.last_done_reason: str | None = None
        self.last_truncated: bool = False

    def is_available(self) -> bool:
        """Return True if the local Ollama service responds on /api/tags."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.RequestException:
            return False

    def list_models(self) -> list[str]:
        """Return names of locally installed Ollama models."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as exc:
            raise OllamaError(
                f"Cannot reach local Ollama server at {self.base_url}: {exc}"
            ) from exc
        except ValueError as exc:
            raise OllamaError(
                "Ollama returned invalid JSON for model listing."
            ) from exc

        models = payload.get("models", [])
        return [str(entry["name"]) for entry in models if "name" in entry]

    def generate(
        self,
        model: str,
        prompt: str,
        temperature: float = 0.1,
        num_predict: int | None = None,
    ) -> str:
        """Send a prompt to a local Ollama model and return its text response."""
        if not model:
            raise OllamaError("No Ollama model selected.")
        endpoint = f"{self.base_url}/api/generate"
        options: dict[str, int | float] = {"temperature": temperature}
        if num_predict is not None:
            options["num_predict"] = num_predict
        body = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": options,
        }
        try:
            response = requests.post(endpoint, json=body, timeout=self.timeout_seconds)
            response.raise_for_status()
            payload = response.json()
        except requests.Timeout as exc:
            raise OllamaError(
                f"Ollama request timed out after {self.timeout_seconds}s for model '{model}'."
            ) from exc
        except requests.ConnectionError as exc:
            raise OllamaError(
                f"Connection failed to local Ollama at {self.base_url}. "
                "Start Ollama with 'ollama serve' and retry."
            ) from exc
        except requests.RequestException as exc:
            raise OllamaError(f"Ollama API error: {exc}") from exc
        except ValueError as exc:
            raise OllamaError("Ollama returned malformed JSON output.") from exc

        text = payload.get("response")
        if not isinstance(text, str) or not text.strip():
            raise OllamaError(
                f"Ollama model '{model}' returned an empty or invalid response."
            )
        done_reason = payload.get("done_reason")
        self.last_done_reason = str(done_reason) if done_reason is not None else None
        self.last_truncated = self.last_done_reason == "length"
        if self.last_truncated:
            logger.warning(
                "Ollama response for model '%s' hit num_predict limit (done_reason=length); "
                "output may be truncated.",
                model,
            )
        return text.strip()
