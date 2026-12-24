import base64
import re

from urllib.parse import quote

from app.services.github_client import GitHubClient
from app.utils.code_analyzer import CodeAnalyzer


class CodeQualityService:

    def __init__(self):
        self.client = GitHubClient()

    async def analyze_code_quality(
        self,
        owner: str,
        repo: str,
        file_path: str
    ) -> dict:

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

        if not file_path.endswith(".py"):
            raise ValueError("Only Python files are supported")

        if (
            "\\" in file_path
            or any(part in ("", ".", "..") for part in file_path.split("/"))
        ):
            raise ValueError("Invalid file path")

        encoded_path = quote(file_path, safe="/")

        response = await self.client.get(
            f"/repos/{owner}/{repo}/contents/{encoded_path}"
        )

        data = response.json()

        if not isinstance(data, dict) or data.get("type") != "file":
            raise ValueError("The specified path is not a file")

        if data.get("size", 0) > 500000:
            raise ValueError("File exceeds the 500 KB analysis limit")

        if data.get("encoding") != "base64":
            raise ValueError("Unsupported file encoding")

        try:
            source_code = base64.b64decode(
                data["content"]
            ).decode("utf-8-sig")

        except UnicodeDecodeError as exc:
            raise ValueError(
                "The source file must use UTF-8 encoding"
            ) from exc

        analysis = CodeAnalyzer.analyze_code(source_code)

        return {
            "repository": f"{owner}/{repo}",
            "file_path": file_path,
            "file_size_bytes": data["size"],
            "file_url": data["html_url"],
            "analysis": analysis
        }
