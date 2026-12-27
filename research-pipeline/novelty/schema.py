"""Shared validation for offline packets and public metadata."""

import json
import re
from datetime import date
from urllib.parse import urlsplit


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON field")
    return result


def loads(data):
    """Decode a bounded UTF-8 packet without silently replacing duplicate keys."""
    require(isinstance(data, bytes) and len(data) <= 1_000_000, "invalid packet size")
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=unique)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("invalid UTF-8 JSON") from exc


def check(condition, field):
    require(condition, f"invalid {field}")


def text(value, field):
    check(isinstance(value, str) and 0 < len(value) <= 4000
          and value.isprintable() and value == value.strip(), field)


def fields(row, names, nested="", optional=""):
    keys = names.split()
    check(isinstance(row, dict) and set(keys + nested.split()) <= row.keys()
          <= set(keys + nested.split() + optional.split()),
          "fields (expected " + names + " " + nested + ")")
    for key in keys:
        text(row[key], key)


def identifier(value):
    check(isinstance(value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", value),
          "identifier")


def day(value):
    check(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value), "date")
    return date.fromisoformat(value)


def citation(value):
    text(value, "citation")
    url = urlsplit(value)
    check(url.scheme == "https" and url.path.startswith("/") and not url.query
          and re.fullmatch(r"(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}", url.netloc)
          and " " not in value, "public citation URL")
    return url
