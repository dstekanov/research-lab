"""Validate tracked package internals and inspect new Git blobs without reading private workspaces."""
import ast
import hashlib
import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("id"):
            require(values["id"] not in self.anchors, "Duplicate HTML id")
            self.anchors.add(values["id"])
        for key in ("href", "src"):
            if values.get(key):
                self.links.append(values[key])


def inspect_links():
    paths = set(git("ls-files").decode().splitlines())
    links, anchors = [], {}
    hashes = 0
    for path in sorted(paths):
        file = ROOT / path
        require(file.is_file() and file.resolve() == file, "Missing or linked " + path)
        if file.name == "SHA256SUMS":
            for line in file.read_text().splitlines():
                sha, name = line.split(maxsplit=1)
                name = name.lstrip("*")
                other = file.parent / name
                require(str(other.relative_to(ROOT)) in paths, "Unknown digest target " + name)
                require(hashlib.sha256(other.read_bytes()).hexdigest() == sha, "Digest mismatch " + name)
                hashes += 1
        if file.suffix == ".json":
            json.loads(file.read_bytes())
        elif file.suffix == ".svg":
            ElementTree.parse(file)
        elif file.suffix == ".md":
            content = re.sub(r"(?ms)^```.*?^```", "", file.read_text())
            anchors[path] = {
                re.sub(r"[^\w -]", "", line.lower()).strip().replace(" ", "-")
                for line in re.findall(r"^#+ (.+)$", content, re.M)
            }
            links.extend((path, link) for link in re.findall(r"\]\(([^)\s]+)\)", content))
        elif file.suffix == ".html" and file.name != "template.html":
            page = Page()
            page.feed(file.read_text())
            anchors[path] = page.anchors
            links.extend((path, link) for link in page.links)
    checked = 0
    for path, link in links:
        dest = urlsplit(link)
        if dest.scheme in ("https", "http", "data"):
            continue
        require(not dest.scheme and not dest.netloc, f"Local URI {path} {link}")
        target = ROOT / path
        if dest.path:
            target = (target.parent / unquote(dest.path)).resolve()
        if target.is_dir():
            target /= "README.md"
        key = str(target.relative_to(ROOT))
        require(key in paths, f"Broken link in {path} to {link}")
        if dest.fragment and key in anchors:
            require(unquote(dest.fragment) in anchors[key], f"Broken anchor in {path} to {link}")
        checked += 1
    print(f"{len(paths)} tracked files, {checked} internal links, {hashes} artifact digests")


def matrix_product(name, text, match):
    """Recognize a Python assignment with a matrix product by a PMF call."""
    if not name.endswith(".py") or not match.group().endswith(".pmf"):
        return False
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return False
    line = text.count("\n", 0, match.start()) + 1
    column = len(text[:match.start()].rsplit("\n", 1)[-1].encode())
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Assign, ast.AugAssign)):
            continue
        expr = node.value
        if (isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.MatMult)
                and isinstance(expr.left, ast.Name) and isinstance(expr.right, ast.Call)
                and isinstance(expr.right.func, ast.Attribute) and expr.right.func.attr == "pmf"
                and (expr.lineno, expr.col_offset) == (line, column)
                and expr.right.func.end_lineno == line
                and expr.right.func.end_col_offset == column + len(match.group().encode())):
            return True
    return False


def history():
    """Heuristic screen, to supplement manual review of patches and images."""
    forbidden = re.compile(
        r"(^|/)(\.local|inputs|threads|work|exports|setup-local|\.env|\.venv)(/|$)"
        r"|\.(mat|zip|stderr|stdout|log|cookies|pyc|pem|key)$"
    )
    sensitive = re.compile(
        r"(?i)/(?:Users|home)/[^/\s|]+/|-----BEGIN [A-Z ]*PRIVATE KEY-----"
        r"|gh[pousr]_[A-Za-z0-9]{25}|sk-[A-Za-z0-9_-]{24}|ADL_[BG]_\d"
        r"|[\w.-]+@(?!example\.(?:org|com)\b)[\w.-]+\.[a-z]{2,}|\bBearer [A-Za-z0-9._-]{24}"
    )
    blobs = set()
    revisions = git("rev-list", "HEAD").splitlines()
    for commit in revisions:
        for row in git("ls-tree", "-r", commit.decode()).decode().splitlines():
            attrs, name = row.split("\t", 1)
            mode, kind, sha = attrs.split()
            require(mode in ("100644", "100755") and kind == "blob" and not forbidden.search(name),
                    f"Review Git path {name}")
            if sha in blobs:
                continue
            blobs.add(sha)
            data = git("cat-file", "blob", sha)
            if name.endswith(".png"):
                require(data.startswith(b"\x89PNG\r\n\x1a\n"), "Invalid PNG " + name)
                continue
            text = data.decode()
            for match in sensitive.finditer(text):
                require(matrix_product(name, text, match),
                        f"Review possible sensitive text in {name} ({sha})")
    print(f"{len(revisions)} commits, {len(blobs)} unique blobs screened")


if __name__ == "__main__":
    inspect_links()
    history()
