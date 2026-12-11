#!/usr/bin/env python3
"""Preview or create a RunPod Serverless endpoint from the shared profile."""

import argparse
import getpass
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import (
    HTTPRedirectHandler,
    ProxyHandler,
    Request,
    build_opener,
)

API_URL = "https://api.runpod.io/v2/serverless"
DEFAULT_PROFILE = Path(__file__).resolve().with_name("runpod-endpoint.json")
VOLUME_PLACEHOLDER = "YOUR_NETWORK_VOLUME_ID"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def load_profile(path, volume_id, name=None, region=None):
    with path.open(encoding="utf-8-sig") as handle:
        profile = json.load(handle)
    if not isinstance(profile, dict) or profile.get("type") != "LOAD_BALANCER":
        raise ValueError("The profile must define a RunPod load-balancing endpoint.")

    workers = profile.get("workers")
    if (
        not isinstance(workers, dict)
        or type(workers.get("min")) is not int
        or workers["min"] != 0
        or type(workers.get("max")) is not int
        or workers["max"] < 1
    ):
        raise ValueError("Set workers.min to 0 and workers.max to at least 1.")

    mounts = profile.get("mounts")
    network = mounts.get("network") if isinstance(mounts, dict) else None
    if not isinstance(network, list) or len(network) != 1 or not isinstance(network[0], dict):
        raise ValueError("The profile must define one network volume.")
    if volume_id == VOLUME_PLACEHOLDER or not re.fullmatch(r"[A-Za-z0-9_-]+", volume_id):
        raise ValueError("Enter your RunPod network volume ID.")
    network[0]["volumeId"] = volume_id

    if name is not None:
        if not name.strip():
            raise ValueError("Enter a nonempty endpoint name.")
        profile["name"] = name.strip()
    if region is not None:
        if not region.strip():
            raise ValueError("Enter the data center ID of your volume.")
        profile["dataCenterIds"] = [region.strip()]
    return profile


def create_endpoint(profile, api_key):
    request = Request(
        API_URL,
        data=json.dumps(profile, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    opener = build_opener(ProxyHandler({}), NoRedirect())
    with opener.open(request, timeout=45) as response:
        created = json.load(response)

    if not isinstance(created, dict) or not created.get("id"):
        raise ValueError("RunPod did not return an endpoint ID.")
    return {key: created.get(key) for key in ("id", "name", "requestUrls")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--volume-id", required=True, help="ID of the prepared network volume")
    parser.add_argument("--name", help="override the endpoint name")
    parser.add_argument("--region", help="override the data center ID")
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE, help="path to an endpoint profile")
    parser.add_argument("--apply", action="store_true", help="create a new endpoint")
    args = parser.parse_args()

    try:
        profile = load_profile(args.profile, args.volume_id, args.name, args.region)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    if not args.apply:
        print(json.dumps(profile, ensure_ascii=False, indent=2))
        return 0

    api_key = os.environ.get("RUNPOD_API_KEY", "").strip()
    if not api_key and sys.stdin.isatty():
        api_key = getpass.getpass("RunPod API key: ").strip()
    if not api_key:
        parser.error("Set RUNPOD_API_KEY or enter the key in an interactive terminal.")

    try:
        created = create_endpoint(profile, api_key)
    except HTTPError as error:
        print(f"RunPod returned HTTP {error.code}. Check the endpoint in RunPod before retrying.", file=sys.stderr)
        return 1
    except (URLError, OSError, ValueError):
        print("RunPod did not confirm creation. Check the endpoint in RunPod before retrying.", file=sys.stderr)
        return 1

    print(json.dumps(created, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
