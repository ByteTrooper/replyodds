"""Rebuild docs/index.html from fixtures/hirist.json.

    python3 tools/build_page.py

No network. The page is a pure function of the committed JSON, which is the point:
a judge can rerun this and get the same page.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def esc(s):
    import html
    return html.escape(str(s if s is not None else ""))


def main():
    data = json.loads((ROOT / "fixtures/hirist.json").read_text())
    page = (ROOT / "tools" / "page_template.py").read_text()
    ns = {}
    exec(compile(page, "page_template.py", "exec"), ns)
    html_out = ns["render_page"](data)
    (ROOT / "docs/index.html").write_text(html_out)
    print("wrote docs/index.html", len(html_out), "bytes")


if __name__ == "__main__":
    main()
