import json
import urllib.error
import urllib.request


class QwenLLMClient:
    """
    Client for communicating with Qwen 2.5 3B through Ollama.
    """

    def __init__(
        self,
        model: str = "qwen2.5:3b",
        base_url: str = "http://localhost:11434"
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.generate_url = f"{self.base_url}/api/generate"

    def generate_json(
        self,
        prompt: str,
        schema: dict
    ) -> dict:
        """
        Generate structured JSON using Qwen and Ollama.
        """

        payload = {
            "model": self.model,
            "prompt": prompt,
            "format": schema,
            "stream": False,
            "options": {
                "temperature": 0
            }
        }

        request = urllib.request.Request(
            self.generate_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=120
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            generated_text = result.get("response", "")

            return json.loads(generated_text)

        except urllib.error.URLError as error:
            raise RuntimeError(
                f"Unable to connect to Ollama: {error}"
            ) from error

        except json.JSONDecodeError as error:
            raise ValueError(
                "Qwen returned an invalid JSON response."
            ) from error

    def health_check(self) -> bool:
        """
        Check whether the Ollama service is available.
        """

        try:
            request = urllib.request.Request(
                f"{self.base_url}/api/tags",
                method="GET"
            )

            with urllib.request.urlopen(
                request,
                timeout=5
            ):
                return True

        except Exception:
            return False