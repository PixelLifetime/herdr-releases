#!/usr/bin/env python3
"""Rebuilds this feed from the latest GitHub releases of the app and the core.

Writes, under this folder (GitHub Pages serves it as is):
  app/latest.json   app/<v>/manifest.json   app/<v>/changelog.md   app/install.sh
  core/latest.json  core/<v>/manifest.json  core/install.sh
Versioned files first, latest.json last, so nobody sees a version whose files
aren't there yet. A file is rewritten only when its content changed.

Env: APP_REPO and CORE_REPO (owner/name); GITHUB_TOKEN, if set, for the API's
rate limit. Standard library only.
"""
import json, os, pathlib, sys, urllib.error, urllib.request

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "herdr-releases-feed"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith(API):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def latest_release(repo):
    try:
        return json.loads(get(f"{API}/repos/{repo}/releases/latest"))
    except urllib.error.HTTPError as e:
        if e.code == 404:  # no release yet
            return None
        raise


def write(path, data):
    p = pathlib.Path(path)
    if p.exists() and p.read_bytes() == data:
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    print(f"wrote {path}")


def publish(kind, repo, versioned):
    release = latest_release(repo)
    if release is None:
        print(f"{repo}: no release yet")
        return
    tag = release["tag_name"]
    version = tag.removeprefix("v")
    assets = {a["name"]: a["browser_download_url"] for a in release["assets"]}
    missing = [name for name in ["manifest.json", "install.sh", *versioned] if name not in assets]
    if missing:
        sys.exit(f"{repo} {tag}: release has no {', '.join(missing)}")
    manifest = get(assets["manifest.json"])
    doc = json.loads(manifest)
    # The app's installer reads "version" from the very start of latest.json.
    if next(iter(doc), None) != "version" or doc["version"] != version:
        sys.exit(f"{repo} {tag}: manifest.json must start with \"version\": \"{version}\"")
    for name in versioned:
        write(f"{kind}/{version}/{name}", get(assets[name]))
    write(f"{kind}/{version}/manifest.json", manifest)
    write(f"{kind}/install.sh", get(assets["install.sh"]))
    write(f"{kind}/latest.json", manifest)


publish("core", os.environ["CORE_REPO"], [])
publish("app", os.environ["APP_REPO"], ["changelog.md"])
