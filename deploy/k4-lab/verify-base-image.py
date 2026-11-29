#!/usr/bin/env python3
"""Recheck the official public image pin; no Docker or private server access. MIT."""
import hashlib
import json
from pathlib import Path
import urllib.request

pin = json.loads((Path(__file__).resolve().parent / "base-image.json").read_text())
token_url = "https://auth.docker.io/token?service=registry.docker.io&scope=repository:" + pin["repository"] + ":pull"
token = json.load(urllib.request.urlopen(token_url, timeout=30))["token"]
request = urllib.request.Request("https://registry-1.docker.io/v2/" + pin["repository"] + "/manifests/" + pin["tag"], headers={
    "Authorization": "Bearer " + token,
    "Accept": "application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json",
})
with urllib.request.urlopen(request, timeout=30) as response:
    data = response.read()
    computed = "sha256:" + hashlib.sha256(data).hexdigest()
    assert computed == response.headers.get("Docker-Content-Digest") == pin["index_digest"], "Official tag moved; review the image pin explicitly"
    platforms = [{**entry["platform"], "digest": entry["digest"]} for entry in json.loads(data)["manifests"]
                 if entry.get("platform", {}).get("os") != "unknown"]
print(json.dumps({"reference": pin["reference"], "computed_digest": computed, "platforms": platforms}, indent=2))
