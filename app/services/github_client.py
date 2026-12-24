import os
from pathlib import Path

import httpx
from dotenv import load_dotenv


ENV_PATH = Path(__file__).resolve().parents[2] / ".env"

load_dotenv(ENV_PATH)


class GitHubClient:

    BASE_URL = "https://api.github.com"

    def __init__(self):

        self.token = os.getenv("GITHUB_TOKEN")

        if not self.token:
            raise ValueError("GitHub token is missing")

        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json"
        }

    async def get(self, endpoint: str, params=None):

        if not endpoint.startswith("/") or endpoint.startswith("//"):
            raise ValueError("Invalid GitHub API endpoint")

        url = f"{self.BASE_URL}{endpoint}"

        try:
            async with httpx.AsyncClient(
                timeout=15.0
            ) as client:

                response = await client.get(
                    url,
                    headers=self.headers,
                    params=params
                )

                if response.status_code == 401:
                    raise ValueError(
                        "Invalid or expired GitHub token"
                    )

                if response.status_code in (403, 429):

                    remaining = response.headers.get(
                        "X-RateLimit-Remaining"
                    )

                    if remaining == "0":
                        raise RuntimeError(
                            "GitHub API rate limit exceeded"
                        )

                    raise RuntimeError(
                        "GitHub access denied or temporarily limited"
                    )

                if response.status_code == 404:
                    raise ValueError(
                        "GitHub resource not found or inaccessible"
                    )

                response.raise_for_status()

                return response

        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "GitHub API request timed out"
            ) from exc

        except httpx.HTTPError as exc:
            raise RuntimeError(
                "GitHub API request failed"
            ) from exc