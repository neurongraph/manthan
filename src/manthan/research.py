from __future__ import annotations
import json
from dataclasses import dataclass, field

import httpx
from loguru import logger

from manthan.model import Capability, Domain


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str


class ResearchError(Exception):
    pass


class ResearchClient:
    """Fetches web search results to enrich sidecar generation prompts."""

    TAVILY_URL = "https://api.tavily.com/search"

    def __init__(
        self,
        provider: str,
        api_key: str,
        max_sources: int = 5,
        timeout: float = 30.0,
    ) -> None:
        if provider != "tavily":
            raise ResearchError(f"Unsupported research provider: {provider!r}. Only 'tavily' is supported.")
        if not api_key:
            raise ResearchError("MANTHAN_RESEARCH_API_KEY is required when research_enabled=True")
        self.provider = provider
        self.api_key = api_key
        self.max_sources = max_sources
        self._client = httpx.Client(timeout=timeout)

    def _tavily_search(self, query: str) -> list[SearchResult]:
        logger.debug("TAVILY SEARCH QUERY: {}", query)
        try:
            response = self._client.post(
                self.TAVILY_URL,
                json={
                    "api_key": self.api_key,
                    "query": query,
                    "max_results": self.max_sources,
                    "search_depth": "advanced",
                    "include_answer": False,
                },
            )
            response.raise_for_status()
            data = response.json()
            logger.debug("TAVILY RESPONSE ↓\n{}\nTAVILY RESPONSE END ↑", json.dumps(data, indent=2))
            results = []
            for item in data.get("results", []):
                results.append(SearchResult(
                    title=item.get("title", ""),
                    url=item.get("url", ""),
                    snippet=item.get("content", ""),
                ))
            return results
        except httpx.HTTPStatusError as e:
            raise ResearchError(f"Tavily returned {e.response.status_code}: {e.response.text}") from e
        except httpx.ConnectError as e:
            raise ResearchError(f"Cannot connect to Tavily: {e}") from e
        except httpx.TimeoutException as e:
            raise ResearchError("Tavily request timed out") from e

    def search(self, query: str) -> list[SearchResult]:
        return self._tavily_search(query)

    def search_capability(self, cap: Capability) -> list[SearchResult]:
        """Build a targeted query for a capability and fetch results."""
        examples_str = ", ".join(cap.examples[:3]) if cap.examples else ""
        query = f"{cap.name} AI engineering practices {examples_str}".strip()
        return self.search(query)

    def search_domain(self, domain: Domain) -> list[SearchResult]:
        """Build a targeted query for a domain and fetch results."""
        query = f"{domain.name} AI engineering maturity {domain.primary_concern}"
        return self.search(query)

    @staticmethod
    def format_snippets(results: list[SearchResult], require_citations: bool = True) -> str:
        """Format search results as a prompt-ready research context block."""
        if not results:
            return ""
        lines = ["Research context (from web search):"]
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. {r.snippet}")
            if require_citations and r.url:
                lines.append(f"   Source: {r.url}")
        return "\n".join(lines)

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> ResearchClient:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
