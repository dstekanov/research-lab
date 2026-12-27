"""Synthetic catalog checks with optional live BR-001 verification."""

import hashlib
import io
import json
import os
import re
from contextlib import redirect_stdout, redirect_stderr
import unittest
from dataclasses import replace
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlsplit

from discovery.adapters import KINDS, PROVIDERS, queries
from discovery.scout import investigate, scout_section
from discovery.__main__ import main
from discovery import BR001, discover, local_check, transport


def record(number=91, **changes):
    item = dict(key=BR001.filename, size=BR001.size, checksum="md5:" + BR001.md5)
    doc = dict(id=number, revision=7, doi=BR001.doi, status="published", files=[item],
               metadata=dict(doi=BR001.doi, access_right="open", license={"id": "cc-zero"}))
    doc.update(changes)
    return doc


def catalog(*rows):
    links = {
        "self": {"href": "/api/v2/files/154749"},
        "stash:version": {"href": "/api/v2/versions/32440"},
        "stash:dataset": {"href": "/api/v2/datasets/doi%3A10.5061%2Fdryad.570pf8n"},
    }
    return dict(
        dryad=dict(identifier="doi:" + BR001.doi, versionNumber=2,
                   _links={"stash:version": {"href": "/api/v2/versions/43267"}}),
        files=dict(count=1, total=1,
                   _links={"self": {"href": "/api/v2/versions/43267/files?per_page=100"}},
                   _embedded={"stash:files": [dict(path=BR001.filename, size=BR001.size,
                                                  _links=links, digestType="md5", digest=BR001.md5)]}),
        search0=dict(hits=dict(hits=rows, total=len(rows))),
        zenodo=record(),
    )


def simulate(data, local="match", known=None):
    def read(url, event):
        value = data[event["step"]]
        if isinstance(value, Exception):
            raise value
        return value if isinstance(value, bytes) else json.dumps(value).encode()

    with patch("discovery.local_check", return_value=local):
        return discover(reader=read, known=known)


class Discovery(unittest.TestCase):
    def test_unseeded_and_known_separate(self):
        data = catalog(record(72))
        report = simulate(data)
        query = parse_qs(urlsplit(report["attempts"][-1]["url"]).query)
        self.assertEqual(query, {"q": ['doi:"' + BR001.doi + '"'], "size": ["5"]})
        dryad, mirror = report["candidates"]
        self.assertEqual((dryad["version"], mirror["revision"], mirror["version"]), (2, 7, None))
        self.assertEqual(mirror["record"], 72)
        self.assertTrue(all(row["pins_agree"] for row in (dryad, mirror)))
        check = simulate(data, known=91)
        self.assertEqual([a["step"] for a in check["attempts"]], ["zenodo"])
        self.assertTrue(check["candidates"][0]["pins_agree"])
        self.assertFalse(simulate(data, known=72)["candidates"][0]["pins_agree"])
        self.assertEqual(len(simulate(catalog())["candidates"]), 1)

    def test_blocked_origin_does_not_stop_search(self):
        for error, reason in [(TimeoutError(), "timeout"), (OSError(), "transport_error"),
                              (transport.Failure("access_denied"), "access_denied"),
                              (b'{"k":1,"k":2}', "malformed"), (b'[]', "malformed"),
                              (b'{"k":NaN}', "malformed"), (b'\xff', "malformed")]:
            data = catalog(record())
            data["dryad"] = error
            report = simulate(data)
            self.assertEqual([a["status"] for a in report["attempts"]], [reason, "ok"])
            self.assertTrue(report["candidates"][0]["pins_agree"])

    def test_custom_pin_does_not_inherit_historical_login(self):
        data = catalog(record())
        pin = replace(BR001, sha256="b" * 64)
        def read(url, event):
            return json.dumps(data[event["step"]]).encode()
        with patch("discovery.local_check", return_value="unavailable"):
            report = discover(pin, reader=read)
        self.assertEqual(report["candidates"][0]["access"], "unknown")

    def test_changed_origin(self):
        for key, value, reason in [("versionNumber", 3, "version_mismatch"),
                                   ("identifier", "different", "doi_mismatch")]:
            data = catalog(record())
            data["dryad"][key] = value
            self.assertEqual(simulate(data)["attempts"][0]["status"], reason)
        data = catalog(record())
        data["files"]["total"] = 2
        self.assertEqual(simulate(data)["attempts"][1]["status"], "incomplete_listing")

    def test_file_version_is_distinct_from_listing(self):
        data = catalog(record())
        item = data["files"]["_embedded"]["stash:files"][0]
        item["_links"]["stash:version"]["href"] = "/api/v2/versions/43267"
        origin, mirror = simulate(data)["candidates"]
        self.assertEqual(origin["file"], "file_version_mismatch")
        self.assertFalse(origin["pins_agree"])
        self.assertTrue(mirror["pins_agree"])

    def test_file_evidence(self):
        for changes, result in [
            ({"checksum": None}, "digest_missing"),
            ({"checksum": "sha1:" + "0"*40}, "unsupported_digest"),
            ({"checksum": "md5:abc"}, "invalid_digest"),
            ({"checksum": "md5:" + "0"*32}, "digest_mismatch"),
            ({"checksum": "sha256:" + BR001.sha256}, "sha256_match"),
            ({"key": BR001.filename.upper()}, "filename_missing"),
            ({"size": 1}, "size_mismatch"),
        ]:
            doc = record()
            doc["files"][0].update(changes)
            row = simulate(catalog(doc))["candidates"][-1]
            self.assertEqual(row["file"], result)
            self.assertEqual(row["pins_agree"], result == "sha256_match")
        doc = record()
        doc["files"] *= 2
        self.assertEqual(simulate(catalog(doc))["candidates"][-1]["file"], "duplicate_filename")
        for state in ("unavailable", "sha256_mismatch", "md5_mismatch"):
            report = simulate(catalog(record()), local=state)
            self.assertFalse(any(r["pins_agree"] for r in report["candidates"]))

    def test_duplicates_conflicts_and_invalid_hits(self):
        data = catalog(None, record(), record(), record(92, doi="different"))
        data["search0"]["hits"]["total"] = 17
        report = simulate(data)
        event = report["attempts"][-1]
        self.assertTrue(event["truncated"])
        self.assertEqual(event["malformed_records"], [0])
        self.assertEqual(event["duplicate_records"], [91])
        _, first, second = report["candidates"]
        self.assertTrue(first["pins_agree"])
        self.assertFalse(second["pins_agree"])
        conflict = simulate(catalog(record(), record(revision=8)))["candidates"][-1]
        self.assertTrue(conflict["conflict"])
        self.assertFalse(conflict["pins_agree"])

    def test_bad_inputs(self):
        for changes in (dict(doi="x"), dict(filename="../file"), dict(size=True), dict(md5="")):
            with self.assertRaises(ValueError):
                replace(BR001, **changes)
        with self.assertRaises(ValueError):
            discover(known="1/download")

    def test_local_digest_only(self):
        raw = b"synthetic"
        pin = replace(BR001, size=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                      md5=hashlib.md5(raw, usedforsecurity=False).hexdigest())
        with patch.object(transport, "ROOT") as root:
            folder = root / "setup-local"
            path = folder / pin.filename
            folder.is_symlink.return_value = path.is_symlink.return_value = False
            path.stat.return_value.st_size = len(raw)
            path.open.side_effect = lambda mode: io.BytesIO(raw)
            self.assertEqual(local_check(pin), "match")
            self.assertEqual(local_check(replace(pin, sha256=BR001.sha256)), "sha256_mismatch")
            path.is_symlink.return_value = True
            self.assertEqual(local_check(pin), "unavailable")


class Transport(unittest.TestCase):
    @patch.object(transport.http.client, "HTTPSConnection")
    def test_metadata_routes_only(self, connection):
        with self.assertRaisesRegex(transport.Failure, "invalid_endpoint"):
            transport.live("https://zenodo.org/api/records/91/files/example/content",
                           {"step": "zenodo"})
        connection.assert_not_called()
        response = connection.return_value.getresponse.return_value.__enter__.return_value
        response.status = 200
        response.headers.get_content_type.return_value = "application/json"
        response.length = None
        data = catalog(record())
        response.read.side_effect = [chunk for step in data
                                     for chunk in (json.dumps(data[step]).encode(), b"")]
        with patch("discovery.local_check", return_value="match"):
            for known in (None, 91):
                report = discover(known=known, reader=transport.live)
                self.assertTrue(all(a["status"] == "ok" for a in report["attempts"]))
        self.assertEqual(connection.return_value.request.call_count, 4)

    def test_limits(self):
        with patch.object(transport, "LIMIT", 4):
            self.assertEqual(transport.read_limited(io.BytesIO(b"1234")), b"1234")
            with self.assertRaisesRegex(transport.Failure, "response_too_large"):
                transport.read_limited(io.BytesIO(b"12345"))
        with patch.object(transport.time, "monotonic", side_effect=[0, 60]):
            with self.assertRaisesRegex(transport.Failure, "timeout"):
                transport.read_limited(io.BytesIO())

    @patch.object(transport.http.client, "HTTPSConnection")
    def test_no_redirect_or_error_body(self, connection):
        response = MagicMock()
        connection.return_value.getresponse.return_value.__enter__.return_value = response
        response.headers.get_content_type.return_value = "text/html"
        response.getheader.return_value = "/login"
        for status, reason in [(401, "access_denied"), (403, "access_denied"),
                               (302, "login"), (429, "http_error"), (200, "html_or_login")]:
            response.status = status
            events = []
            transport.attempt(transport.live, events, "zenodo",
                              "https://zenodo.org/api/records/91", dict)
            self.assertEqual(events[0]["status"], reason)
            self.assertEqual(events[0]["http"], status)
        response.read.assert_not_called()
        self.assertEqual(connection.return_value.request.call_count, 5)


@unittest.skipUnless(os.getenv("RP15_LIVE") == "1", "explicit public API opt-in")
class Live(unittest.TestCase):
    def check_catalog(self, known):
        report = discover(known=known, reader=transport.live)
        self.assertTrue(any(row.get("record") == 5034463 and row["pins_agree"]
                            and row["cc0"] and row["public"]
                            for row in report["candidates"]), report)

    def test_adapters(self):
        for provider in PROVIDERS:
            if provider == "official":
                continue
            with self.subTest(provider=provider):
                seeds = {"title": "Statistical context"} if provider == "osf" else {"doi": BR001.doi}
                result = investigate(seeds, providers=[provider], reader=transport.Reader(online=True))
                self.assertTrue(result["attempts"])
                for event in result["attempts"]:
                    self.assertEqual(event["status"], "ok")
                    self.assertNotIn("malformed_records", event)

    def test_search(self):
        self.check_catalog(None)

    def test_known(self):
        self.check_catalog(5034463)


def synthetic_reader(table):
    def read(url, event):
        step = event["step"]
        if not re.fullmatch(transport.ROUTES[step], url):
            raise AssertionError(step)
        doc = table[step]
        if isinstance(doc, Exception):
            raise doc
        return json.dumps(doc).encode()
    return read


def official_doc():
    return {"@type": "Dataset", "url": "https://example.org/lab/catalog",
            "name": "Synthetic dataset", "creator": {"name": "Example Group"},
            "publisher": "Example Lab", "citation": "Synthetic paper",
            "identifier": BR001.doi, "sameAs": ["10.1234/example"], "version": "1",
            "distribution": [{"name": BR001.filename, "contentSize": BR001.size,
                              "sha256": BR001.sha256}]}


class Scout(unittest.TestCase):
    def test_all_catalogs_and_provenance(self):
        base = catalog(record())
        table = dict(
            dryad_search={"_embedded": {"stash:datasets": [base["dryad"]]}, "total": 1},
            files=base["files"], zenodo_search=base["search0"],
            datacite=dict(data=[dict(id=BR001.doi, attributes=dict(
                titles=[dict(title="Example")], rightsList=[dict(rightsIdentifier="cc0")],
                relatedIdentifiers=[dict(relatedIdentifier="10.1234/example")]))]),
            crossref=dict(message=dict(items=[dict(DOI="10.1234/example", title=["Article"],
                relation={"references": [dict(id=BR001.doi)]})])),
            osf=dict(data=[dict(id="abcde", attributes=dict(title="Project", public=True))]),
            github=dict(items=[dict(full_name="group/project", private=False,
                                    license=dict(spdx_id="MIT"))]),
            figshare=[dict(id=7, doi=BR001.doi)],
            figshare_detail=dict(id=7, doi=BR001.doi, is_embargoed=True,
                files=[dict(name=BR001.filename, size=BR001.size, computed_md5=BR001.md5)]))
        result = investigate({"doi": BR001.doi, "title": "Example"}, reader=synthetic_reader(table),
                             official=[official_doc()], filename=BR001.filename,
                             checksum="md5:" + BR001.md5)
        rows = {row["provider"]: row for row in result["candidates"]}
        self.assertEqual(set(rows), set(PROVIDERS))
        self.assertEqual(len(rows), len(result["candidates"]))
        self.assertEqual(rows["dryad"]["file"], "md5_match")
        self.assertEqual(rows["zenodo"]["status"], "probable_match")
        self.assertEqual([result["attempts"][i]["seed"] for i in rows["zenodo"]["attempts"]],
                         ["doi", "title"])
        self.assertEqual(rows["figshare"]["status"], "inaccessible")
        self.assertEqual(rows["datacite"]["license"], "cc0")
        self.assertEqual(rows["datacite"]["related"], ["10.1234/example"])
        self.assertEqual(rows["crossref"]["related"], [BR001.doi])
        self.assertEqual(rows["crossref"]["status"], "unresolved")
        self.assertEqual(rows["github"]["license"], "MIT")
        self.assertEqual(rows["osf"]["access"], "public_metadata")
        self.assertTrue(all(e["status"] == "ok" for e in result["attempts"]))
        json.dumps(result, allow_nan=False)

    def test_search_fields(self):
        terms = dict(doi="https://doi.org/" + BR001.doi, title="dataset",
                     publication="Synthetic paper", filename=BR001.filename,
                     checksum="sha256:" + BR001.sha256, lab="Example Lab",
                     author="Example Group", repository="example.org", related="10.1234/example")
        self.assertEqual(set(terms), set(KINDS))
        for key, term in terms.items():
            with self.subTest(key=key):
                report = investigate({key: term}, providers=["official"], official=[official_doc()])
                self.assertEqual(len(report["candidates"]), 1)
                for _, step, url in queries(key, term):
                    self.assertRegex(url, "^" + transport.ROUTES[step] + "$")
                    self.assertIn(term, str(parse_qs(urlsplit(url).query)))
        for key, value in [("filename", BR001.filename.upper()), ("checksum", "md5:" + BR001.md5)]:
            self.assertFalse(investigate({key: value}, providers=["official"],
                                         official=[official_doc()])["candidates"])

    def test_evidence_thresholds(self):
        def check(**kwargs):
            return investigate({"doi": BR001.doi}, providers=["official"], official=[official_doc()],
                               filename=BR001.filename, **kwargs)["candidates"][0]
        digest = "sha256:" + BR001.sha256
        self.assertEqual(check()["status"], "probable_match")
        self.assertEqual(check(checksum=digest, size=BR001.size)["status"], "verified_file")
        self.assertEqual(check(checksum=digest, size=1)["status"], "unresolved")
        self.assertEqual(check(checksum="sha256:" + "0"*64)["file"], "digest_mismatch")
        self.assertEqual(check(versions={"official": "2"})["status"], "version_mismatch")
        self.assertEqual(check(versions={"zenodo": "2"})["version_check"], "unknown")

    def test_no_verification_for_missing_size_or_duplicate_names(self):
        for change, expected in [("missing", "probable_match"), ("duplicate", "unresolved")]:
            doc = record()
            doc["files"][0]["checksum"] = "sha256:" + BR001.sha256
            if change == "missing":
                del doc["files"][0]["size"]
            else:
                doc["files"] *= 2
            reader = synthetic_reader(dict(zenodo_search=catalog(doc)["search0"]))
            report = investigate({"filename": BR001.filename}, providers=["zenodo"], reader=reader,
                                 checksum="sha256:" + BR001.sha256, size=BR001.size)
            self.assertEqual(report["candidates"][0]["status"], expected)

    def test_no_external_listing_links(self):
        base = catalog()
        base["dryad"]["_links"]["stash:version"]["href"] = "https://example.org/download"
        table = dict(dryad_search={"_embedded": {"stash:datasets": [base["dryad"]]}, "total": 1})
        result = investigate({"doi": BR001.doi}, providers=["dryad"], reader=synthetic_reader(table))
        self.assertEqual(len(result["attempts"]), 1)
        self.assertEqual(result["attempts"][0]["invalid_listing_links"], [0])

    def test_bad_records_conflict_and_access(self):
        changed = record()
        changed["metadata"]["version"] = "2"
        table = dict(dryad_search=transport.Failure("login"),
                     zenodo_search=catalog(None, record(), changed)["search0"])
        result = investigate({"doi": BR001.doi}, providers=["dryad", "zenodo"],
                             reader=synthetic_reader(table))
        self.assertEqual(result["attempts"][1]["malformed_records"], [0])
        self.assertEqual(result["candidates"][0]["status"], "unresolved")
        self.assertEqual(result["candidates"][0]["alternatives"][0]["version"], "2")
        section = scout_section(result)
        self.assertIn("inaccessible", section)
        self.assertIn("## Sources and search limits", section)
        self.assertNotIn("https://", section)

    def test_pause_and_mismatched_listing(self):
        calls = []
        def rate_limited(url, event):
            calls.append(url)
            event["http"] = 429
            raise transport.Failure("http_error")

        result = investigate({"title": "test", "lab": "group"}, providers=["zenodo"],
                             reader=rate_limited)
        self.assertEqual(len(calls), 1)
        self.assertEqual(result["attempts"][-1]["status"], "provider_paused")
        base = catalog()
        item = base["files"]["_embedded"]["stash:files"][0]
        item["_links"]["stash:dataset"]["href"] += "changed"
        table = dict(dryad_search={"_embedded": {"stash:datasets": [base["dryad"]]}, "total": 1},
                     files=base["files"])
        result = investigate({"doi": BR001.doi}, providers=["dryad"], reader=synthetic_reader(table))
        self.assertEqual(result["attempts"][-1]["status"], "file_dataset_mismatch")
        self.assertEqual(result["candidates"][0]["status"], "unresolved")

    def test_reject_invalid_search(self):
        for seeds in ({}, {"doi": "bad"}, {"filename": "../x"}, {"checksum": "sha256:x"},
                      {"author": "bad\nline"}, {"lab": "a"*301}, {"unknown": "x"}):
            with self.assertRaises(ValueError):
                investigate(seeds)
        for kwargs in (dict(size=False), dict(providers=["unknown"]), dict(versions={"osf": ""})):
            with self.assertRaises(ValueError):
                investigate({"title": "test"}, **kwargs)

    def test_cli(self):
        stdin = MagicMock()
        stdin.buffer = io.BytesIO(json.dumps([official_doc()]).encode())
        with patch("sys.stdin", stdin), redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(["scout", "--official-stdin", "--provider", "official",
                                   "--title", "Synthetic", "--markdown"]), 0)
        self.assertIn("unresolved", output.getvalue())
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main(["scout", "--version", "invalid"])
        self.assertEqual(error.exception.code, 2)


class Snapshots(unittest.TestCase):
    url = "https://zenodo.org/api/records/91"

    @patch.object(transport.time, "sleep")
    @patch.object(transport, "live")
    def test_retries(self, live, sleep):
        for settings in (dict(timeout=0), dict(retries=4), dict(timeout=True)):
            with self.assertRaises(ValueError):
                transport.Reader(**settings)
        reader = transport.Reader(online=True, retries=2, timeout=5)
        event = dict(step="zenodo")
        live.side_effect = [TimeoutError(), b"{}"]
        self.assertEqual(reader(self.url, event), b"{}")
        self.assertEqual(live.call_args.args[2], 5)
        sleep.assert_called_once_with(1)
        live.side_effect = transport.Failure("access_denied")
        with self.assertRaises(transport.Failure):
            reader(self.url, event)
        self.assertEqual(live.call_count, 3)

    @patch.object(transport, "live", return_value=b"{}")
    @patch.object(transport, "ROOT")
    @patch.object(transport.tempfile, "NamedTemporaryFile")
    @patch.object(transport.os, "replace")
    def test_private_cache(self, replace_file, temp, root, live):
        folder = root / ".local"
        path = folder / "snapshot"
        folder.is_symlink.return_value = path.is_symlink.return_value = False
        event = dict(step="zenodo")
        transport.Reader(online=True, cache=True)(self.url, event)
        temp.return_value.__enter__.return_value.write.assert_called_once_with(b"{}")
        replace_file.assert_called_once()
        path.stat.return_value.st_mtime = 1
        path.open.return_value = io.BytesIO(b"{}")
        reader = transport.Reader(cache=True)
        self.assertEqual(reader(self.url, event), b"{}")
        self.assertEqual(event["source"], "cache")
        path.is_file.return_value = False
        with self.assertRaisesRegex(transport.Failure, "cache_miss"):
            reader(self.url, event)
        path.is_symlink.return_value = True
        with self.assertRaisesRegex(transport.Failure, "unsafe_cache"):
            reader(self.url, event)
        live.assert_called_once()


if __name__ == "__main__":
    unittest.main()
