"""Site checks run by CI before every deploy.

Fails when a local link/image is missing, an <img> has no alt text,
the page has no <title>, or an image is larger than MAX_KB.
Usage: python3 tools/check.py site
"""
import os
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote

MAX_KB = 600


class Collect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.errors, self.title = [], [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self.title = True
        if tag == "img" and not (a.get("alt") or "").strip():
            self.errors.append(f"<img src={a.get('src')}> has no alt text")
        for key in ("href", "src"):
            if a.get(key):
                self.refs.append(a[key])


def check(root):
    errors = []
    for page in [f for f in os.listdir(root) if f.endswith(".html")]:
        p = Collect()
        p.feed(open(os.path.join(root, page), encoding="utf-8").read())
        errors += [f"{page}: {e}" for e in p.errors]
        if not p.title:
            errors.append(f"{page}: missing <title>")
        for ref in p.refs:
            u = urlparse(ref)
            if u.scheme or ref.startswith("#"):
                continue  # external links and in-page anchors are not files
            path = os.path.join(root, unquote(u.path))
            if os.path.isdir(path):
                path = os.path.join(path, "index.html")
            if not os.path.isfile(path):
                errors.append(f"{page}: missing file {ref}")
            elif path.endswith((".jpg", ".png")) and os.path.getsize(path) > MAX_KB * 1024:
                errors.append(f"{page}: {ref} is over {MAX_KB} KB")
    return errors


def _selftest():
    import tempfile
    d = tempfile.mkdtemp()
    open(os.path.join(d, "ok.jpg"), "wb").write(b"x")
    open(os.path.join(d, "index.html"), "w").write(
        '<title>t</title><img src="ok.jpg" alt="a"><img src="gone.jpg" alt="b">'
        '<img src="ok.jpg"><a href="https://x.y">x</a><a href="#top">t</a>')
    errs = check(d)
    assert any("missing file gone.jpg" in e for e in errs), errs
    assert any("no alt text" in e for e in errs), errs
    assert len(errs) == 2, errs


if __name__ == "__main__":
    _selftest()
    errs = check(sys.argv[1] if len(sys.argv) > 1 else "site")
    for e in errs:
        print("FAIL", e)
    print(f"{len(errs)} problem(s)")
    sys.exit(1 if errs else 0)
