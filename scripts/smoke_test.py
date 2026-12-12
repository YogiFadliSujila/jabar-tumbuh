#!/usr/bin/env python
"""Production smoke test for the deployed API and frontend.

Usage:
    python scripts/smoke_test.py --api https://<api>.onrender.com \
        --web https://<web>.vercel.app
"""

from __future__ import annotations

import argparse

import httpx


def check(client: httpx.Client, url: str, *, expected: int = 200) -> dict:
    response = client.get(url)
    print(f"GET {url} -> {response.status_code}")
    if response.status_code != expected:
        raise SystemExit(f"Expected {expected}, got {response.status_code}: {url}")
    return response.json()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", required=True)
    parser.add_argument("--web", required=True)
    args = parser.parse_args(argv)
    api = args.api.rstrip("/")
    web = args.web.rstrip("/")

    with httpx.Client(timeout=60, follow_redirects=True) as client:
        check(client, f"{api}/health")
        datasets = check(client, f"{api}/api/v1/meta/datasets")
        if datasets["meta"]["n"] != 22:
            raise SystemExit(f"Expected 22 datasets, got {datasets['meta']['n']}")
        summary = check(client, f"{api}/api/v1/indicators/stunting_pct/summary?year=2024")
        if summary["meta"]["n"] != 27:
            raise SystemExit(f"Expected 27 regions, got {summary['meta']['n']}")
        insights = check(client, f"{api}/api/v1/insights?status=validated")
        if insights["meta"]["n"] < 10:
            raise SystemExit("Expected at least 10 validated insights")
        check(client, f"{api}/api/v1/data-quality")

        second = client.get(f"{api}/api/v1/meta/datasets")
        print(f"cache header: {second.headers.get('x-cache')}")
        if second.headers.get("x-cache") != "HIT":
            raise SystemExit("Expected cache HIT on second metadata request")

        preflight = client.options(
            f"{api}/api/v1/meta/datasets",
            headers={
                "Origin": web,
                "Access-Control-Request-Method": "GET",
            },
        )
        print(f"OPTIONS CORS -> {preflight.status_code}")
        if preflight.headers.get("access-control-allow-origin") != web:
            raise SystemExit("CORS allow-origin does not match web URL")

        page = client.get(web)
        print(f"GET {web} -> {page.status_code}")
        if page.status_code != 200 or "Dashboard Stunting" not in page.text:
            raise SystemExit("Frontend root did not contain the dashboard title")
        if "galura.jabarprov.go.id" in page.text:
            raise SystemExit("Frontend HTML references Galura directly")

    print("Smoke test passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
