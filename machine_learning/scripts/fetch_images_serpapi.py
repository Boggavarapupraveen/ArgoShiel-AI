"""
Optional helper script to query reference pest/insect images via SerpApi Yandex Images.
Requires SERPAPI_API_KEY in your .env file.
Always verify image licensing and annotate bounding boxes before training YOLOv8n.
"""
import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import httpx
from backend.app.core.config import settings


def search_images(query: str, max_results: int = 20) -> list[dict]:
    if not settings.SERPAPI_API_KEY:
        raise RuntimeError(
            "SERPAPI_API_KEY is not set in .env. Add your SerpApi key before running image search."
        )

    parsed = urlparse(settings.SERPAPI_ENDPOINT)
    base_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
    base_params = {k: v[0] for k, v in parse_qs(parsed.query).items()}
    base_params.update({"text": query, "api_key": settings.SERPAPI_API_KEY})

    resp = httpx.get(base_url, params=base_params, timeout=20.0)
    resp.raise_for_status()
    data = resp.json()

    results = []
    for item in data.get("images_results", [])[:max_results]:
        results.append(
            {
                "title": item.get("title"),
                "original_url": item.get("original"),
                "thumbnail_url": item.get("thumbnail"),
                "source": item.get("source"),
                "query": query,
            }
        )
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Search pest reference images via SerpApi Yandex Images")
    parser.add_argument("--query", required=True, help='e.g. "Spodoptera frugiperda larva maize"')
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--out", type=Path, default=Path("machine_learning/dataset/serpapi_results.json"))
    args = parser.parse_args()

    items = search_images(args.query, max_results=args.limit)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(items, indent=2), encoding="utf-8")
    print(f"Saved {len(items)} image metadata records to {args.out}")
