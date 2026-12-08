"""Visible text of a page: everything outside <style> and <script>, tags removed, entities unescaped, whitespace collapsed."""
import html, re, sys
def page_text(raw):
    raw = re.sub(r"(?is)<(style|script)\b.*?</\1\s*>", " ", raw)
    raw = re.sub(r"(?s)<!--.*?-->", " ", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(raw)).strip()
if __name__ == "__main__":
    print(page_text(open(sys.argv[1], encoding="utf-8").read()))
