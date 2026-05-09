import logging
import os
import sys
from typing import Any

import httpx
from fastmcp import FastMCP

logging.basicConfig(level=logging.INFO, stream=sys.stderr)
logger = logging.getLogger("mcp-pr-checker")

mcp = FastMCP("github-pr-checker")

GITHUB_API = "https://api.github.com"


async def fetch_open_prs(owner: str, repo: str) -> list[dict[str, Any]]:
    """Fetch open pull requests from GitHub REST API."""
    url = f"{GITHUB_API}/repos/{owner}/{repo}/pulls"
    params = {"state": "open", "per_page": 100}
    headers = {"Accept": "application/vnd.github.v3+json"}

    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, params=params, headers=headers)
        response.raise_for_status()
        return response.json()


def format_pr(pr: dict[str, Any]) -> str:
    number = pr.get("number", "?")
    title = pr.get("title", "(no title)")
    user = pr.get("user", {}) or {}
    login = user.get("login", "unknown")
    url = pr.get("html_url", "")
    return f"#{number}: {title} — @{login}\n   {url}"


@mcp.tool()
async def list_open_pull_requests(owner: str, repo: str) -> str:
    """List all open pull requests for a GitHub repository.

    Args:
        owner: GitHub username or organization name.
        repo: Repository name.
    """
    try:
        prs = await fetch_open_prs(owner, repo)
    except httpx.HTTPStatusError as e:
        logger.exception("GitHub API error")
        return f"GitHub API error: {e.response.status_code} — {e.response.text[:200]}"
    except Exception as e:
        logger.exception("Unexpected error")
        return f"Error: {e!s}"

    if not prs:
        return f"No open pull requests found in {owner}/{repo}."

    lines = [f"Open pull requests in {owner}/{repo} ({len(prs)}):", ""]
    for pr in prs:
        lines.append(format_pr(pr))
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
