"""Bounded anonymous metadata reads. Optional private snapshots, no redirects or cookies."""

import hashlib
import http.client
import json
import os
import re
import tempfile
import time
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

LIMIT = 4_000_000
TIMEOUT = 12
ROOT = Path(__file__).resolve().parents[2]
QUERY = r"[A-Za-z0-9_.~%+*-]+"
ROUTES = {
    "datacite": rf"https://api\.datacite\.org/dois\?query={QUERY}&page%5Bsize%5D=5",
    "crossref": rf"https://api\.crossref\.org/works\?query(?:\.author|\.title)?={QUERY}&rows=5",
    "zenodo_search": rf"https://zenodo\.org/api/records\?q={QUERY}&size=5",
    "dryad_search": rf"https://datadryad\.org/api/v2/search\?q={QUERY}&per_page=5",
    "figshare": rf"https://api\.figshare\.com/v2/articles\?(?:doi|resource_doi)={QUERY}&page_size=5",
    "figshare_detail": r"https://api\.figshare\.com/v2/articles/[1-9][0-9]*",
    "osf": rf"https://api\.osf\.io/v2/nodes/\?filter%5Btitle%5D={QUERY}&page%5Bsize%5D=5",
    "github": rf"https://api\.github\.com/search/repositories\?q={QUERY}&per_page=5",
    "dryad": r"https://datadryad\.org/api/v2/datasets/doi%3A10\.5061%2Fdryad\.[a-z0-9.]+",
    "files": r"https://datadryad\.org/api/v2/versions/[0-9]+/files\?per_page=100",
    "search0": r"https://zenodo\.org/api/records\?q=doi%3A%2210\.5061%2Fdryad\.[a-z0-9.]+%22&size=5",
    "zenodo": r"https://zenodo\.org/api/records/[0-9]+",
}


class Failure(Exception):
    pass


def read_limited(stream, timeout=TIMEOUT):
    data = bytearray()
    deadline = time.monotonic() + timeout
    while True:
        chunk = stream.read(min(65536, LIMIT + 1 - len(data)))
        if time.monotonic() > deadline:
            raise Failure("timeout")
        if not chunk:
            return bytes(data)
        data.extend(chunk)
        if len(data) > LIMIT:
            raise Failure("response_too_large")


def live(url, event, timeout=TIMEOUT):
    # URLs are constructed by the adapters, never extracted from a response.
    parts = urlsplit(url)
    if event["step"] not in ROUTES or not re.fullmatch(ROUTES[event["step"]], url):
        raise Failure("invalid_endpoint")
    with closing(http.client.HTTPSConnection(parts.netloc, timeout=timeout)) as conn:
        conn.request("GET", parts.path + ("?" + parts.query if parts.query else ""),
                     headers={"Accept": "application/json", "User-Agent": "RP15-Scout/1"})
        with conn.getresponse() as response:
            status = event["http"] = response.status
            if status in (401, 403):
                raise Failure("access_denied")
            if 300 <= status < 400:
                location = response.getheader("Location", "").lower()
                raise Failure("login" if "login" in location else "redirect")
            if status == 503 and response.getheader("Retry-After"):
                raise Failure("retry_later")
            if status != 200:
                raise Failure("http_error")
            mime = response.headers.get_content_type()
            if mime != "application/json" and not mime.endswith("+json"):
                raise Failure("html_or_login" if mime == "text/html" else "unexpected_type")
            if response.length is not None and response.length > LIMIT:
                raise Failure("response_too_large")
            body = read_limited(response, timeout)
            if response.length:
                raise Failure("truncated")
            return body


def replay(url, event):
    if event["step"] not in ROUTES:
        raise Failure("invalid_endpoint")
    folder = ROOT / ".local"
    path = folder / (event["step"] + ".json")
    if folder.is_symlink() or path.is_symlink() or not path.is_file():
        raise Failure("missing_probe")
    with path.open("rb") as stream:
        return read_limited(stream)


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def invalid_number(value):
    raise ValueError


def attempt(reader, events, step, url, parse):
    event = dict(step=step, url=url, utc=datetime.now(timezone.utc).isoformat())
    events.append(event)
    try:
        raw = reader(url, event)
        if len(raw) > LIMIT:
            raise Failure("response_too_large")
        event["response_sha256"] = hashlib.sha256(raw).hexdigest()
        document = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                              parse_constant=invalid_number)
        if not isinstance(document, dict) and not (step == "figshare" and isinstance(document, list)):
            raise ValueError
        result = parse(document)
        event["status"] = "ok"
        return result
    except Failure as exc:
        event["status"] = str(exc)
    except TimeoutError:
        event["status"] = "timeout"
    except (OSError, http.client.HTTPException):
        event["status"] = "transport_error"
    except (IndexError, KeyError, ValueError, TypeError, AttributeError, RecursionError, OverflowError):
        event["status"] = "malformed"
    return None


class Reader:
    """URL-keyed private snapshots. Offline reads never fall through to HTTPS."""

    def __init__(self, *, online=False, timeout=12, retries=0, cache=False):
        if type(online) is not bool or type(cache) is not bool:
            raise ValueError("invalid transport mode")
        if type(timeout) is not int or not 1 <= timeout <= 60:
            raise ValueError("invalid timeout")
        if type(retries) is not int or not 0 <= retries <= 3:
            raise ValueError("invalid retries")
        self.online, self.timeout, self.retries, self.cache = online, timeout, retries, cache

    def __call__(self, url, event):
        if not re.fullmatch(ROUTES.get(event["step"], r"(?!)"), url):
            raise Failure("invalid_endpoint")
        folder = ROOT / ".local"
        path = folder / ("metadata-" + hashlib.sha256(url.encode()).hexdigest() + ".json")
        if self.cache:
            event["source"] = "live" if self.online else "cache"
            if folder.is_symlink() or path.is_symlink():
                raise Failure("unsafe_cache")
            if not self.online:
                if not path.is_file():
                    raise Failure("cache_miss")
                event.update(source="cache", saved_utc=datetime.fromtimestamp(
                    path.stat().st_mtime, timezone.utc).isoformat())
                with path.open("rb") as stream:
                    return read_limited(stream, self.timeout)
        if not self.online:
            raise Failure("offline")
        event.update(source="live", retries=[])
        for index in range(self.retries + 1):
            try:
                data = live(url, event, self.timeout)
                break
            except (TimeoutError, ConnectionError, Failure) as exc:
                status = event.get("http")
                if index == self.retries or str(exc) == "retry_later" or (isinstance(exc, Failure)
                        and str(exc) != "timeout" and status not in (502, 503, 504)):
                    raise
                event["retries"].append(event.pop("http", None) or "connection")
                time.sleep(2**index)
        if self.cache:
            try:
                folder.mkdir(mode=0o700, exist_ok=True)
                with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
                    tmp.write(data)
                os.replace(tmp.name, path)
                event["cached"] = True
            except OSError:
                event["cached"] = False
        return data
