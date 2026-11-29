"""Collect genuine query URLs published in official open-data catalogs."""

from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
from hashlib import file_digest
import json
import time
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from prepare import LOCAL


US = "https://api.gsa.gov/technology/datagov/v4/search"
UK = "https://www.data.gov.uk/api/3/action/package_search"
TOPICS = (
    "finance", "education", "health", "transport", "housing", "business", "energy",
    "wildlife", "water", "weather", "agriculture", "security", "public safety",
    "statistics", "employment", "maps", "public services",
)


def request_json(endpoint, parameters):
    request = Request(endpoint + "?" + urlencode(parameters), headers={"Accept": "application/json"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=18) as response:
                return json.load(response)
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
        except TimeoutError:
            if attempt == 2:
                raise
        time.sleep(2 ** attempt)


def urls_us(topic):
    body = request_json(US, {"api_key": "DEMO_KEY", "per_page": 100, "q": topic})
    for dataset in body["results"]:
        metadata = dataset.get("dcat") or {}
        for item in metadata.get("distribution") or []:
            for field in ("accessURL", "downloadURL"):
                yield item.get(field)


def urls_uk(topic):
    body = request_json(UK, {"rows": 100, "q": topic})
    for dataset in body["result"]["results"]:
        for resource in dataset.get("resources") or []:
            yield resource.get("url")


def government_url(raw, suffixes):
    if not isinstance(raw, str) or len(raw) > 2048:
        return False
    try:
        parsed = urlsplit(raw)
        host = parsed.hostname or ""
        return (
            parsed.scheme in ("https", "http") and parsed.username is None
            and bool(parsed.query) and host.endswith(suffixes)
        )
    except ValueError:
        return False


def collect(scan, suffixes):
    unique = set()
    unavailable_topics = []
    for topic in TOPICS:
        try:
            unique.update(url for url in scan(topic) if government_url(url, suffixes))
        except (OSError, ValueError, KeyError) as exc:
            unavailable_topics.append({"topic": topic, "reason": type(exc).__name__})
    return unique, unavailable_topics


def main():
    LOCAL.mkdir(parents=True, exist_ok=True)
    path = LOCAL / "publisher_query_development.csv"
    temporary = path.with_suffix(".part")
    with ThreadPoolExecutor(max_workers=2) as executor:
        usa = executor.submit(collect, urls_us, (".gov", ".mil"))
        uk = executor.submit(collect, urls_uk, (".gov.uk", ".police.uk", ".nhs.uk"))
        results = {
            "us_catalog_query": (US, usa.result()),
            "uk_catalog_query": (UK, uk.result()),
        }
    manifest = {"retrieved_utc": datetime.now(timezone.utc).isoformat(), "sources": {}}
    with temporary.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(("url", "label", "source"))
        for source, (endpoint, (urls, unavailable)) in results.items():
            writer.writerows((url, 0, source) for url in sorted(urls))
            manifest["sources"][source] = {
                "endpoint": endpoint, "urls": len(urls),
                "hosts": len({urlsplit(url).hostname for url in urls}),
                "unavailable_topics": unavailable,
            }
            print(f"{source}: {len(urls):,} official resource URLs with queries.", flush=True)
    temporary.replace(path)
    with path.open("rb") as stream:
        manifest["sha256"] = file_digest(stream, "sha256").hexdigest()
    (LOCAL / "publisher_query_provenance.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
