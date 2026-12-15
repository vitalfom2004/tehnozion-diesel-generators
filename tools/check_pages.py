"""Проверка ссылок справочника без отправки форм или изменения данных."""
from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urljoin

HOME = "https://tz-krd.ru/"
INDEX = Path(__file__).resolve().parents[1] / "data" / "pages.json"


def clean(text):
    return " ".join(text.split())


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.canonicals = []
        self.title = []
        self.heading = []
        self.body = []
        self.tag = ""

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if tag in ("title", "h1", "style", "script", "noscript"):
            self.tag = tag
        if tag == "a" and info.get("href"):
            self.links.add(urljoin(HOME, info["href"]))
        if tag == "link" and "canonical" in (info.get("rel") or "").lower().split():
            self.canonicals.append(info.get("href"))

    def handle_endtag(self, tag):
        if tag == self.tag:
            self.tag = ""

    def handle_data(self, data):
        if self.tag == "title":
            self.title.append(data)
        elif self.tag == "h1":
            self.heading.append(data)
        elif not self.tag:
            self.body.append(data)


def fetch(url):
    response = subprocess.run(
        ["curl", "-q", "-fsS", "--max-time", "25", "--connect-timeout", "8",
         "--compressed", "--max-filesize", "7000000", "-w", "\n%{http_code}", url],
        capture_output=True, check=False,
    )
    if response.returncode:
        raise ValueError(response.stderr.decode(errors="replace").strip())
    content, _, status = response.stdout.rpartition(b"\n")
    if status != b"200":
        raise ValueError(f"HTTP {status.decode()}")
    page = Page()
    page.feed(content.decode("utf-8"))
    page.close()
    return page


def check_page(kw, url):
    page = fetch(url)
    if page.canonicals != [url]:
        raise ValueError(f"канонический адрес {page.canonicals!r}")
    title = clean(" ".join(page.title))
    power = re.compile(rf"(?<!\d){kw}\s*кВт\b", re.IGNORECASE)
    if not power.search(title):
        raise ValueError(f"нет ожидаемой мощности в заголовке {title!r}")
    if not power.search(clean(" ".join(page.heading))):
        raise ValueError("не совпала мощность в H1")
    if not re.search(rf"\bмощность\s*:\s*{kw}\s*кВт\b",
                     clean(" ".join(page.body)), re.IGNORECASE):
        raise ValueError("не совпала мощность в характеристиках")
    return title


def read_index():
    data = json.loads(INDEX.read_text(encoding="utf-8"))
    date.fromisoformat(data["checked_on"])
    items = data["pages"]
    if not items:
        raise ValueError("список страниц пуст")
    seen = set()
    for item in items:
        kw = item["kw"]
        if type(kw) is not int or kw <= 0 or kw in seen:
            raise ValueError(f"неверная или повторная мощность {kw!r}")
        if item["url"] != f"{HOME}{kw}kvt":
            raise ValueError(f"некорректный адрес для {kw} кВт")
        seen.add(kw)
    return items


def main():
    items = read_index()
    links = fetch(HOME).links
    errors = 0
    for item in items:
        kw, url = item["kw"], item["url"]
        try:
            if url not in links:
                raise ValueError("ссылка отсутствует на главной")
            current = check_page(kw, url)
            if current != item["title"]:
                raise ValueError(f"изменился заголовок {current!r}")
            print(f"OK  {kw:4} кВт  {url}")
        except (ValueError, OSError) as exc:
            print(f"ERR {url} — {exc}", file=sys.stderr)
            errors += 1
    print(f"Подтверждено {len(items) - errors} из {len(items)}")
    return int(bool(errors))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Проверка прервана — {error}")
