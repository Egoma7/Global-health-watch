"""Generate a portable review queue from public health agency listings."""

import json, re
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen
from urllib.parse import urljoin, urlsplit
from html import escape
from bs4 import BeautifulSoup

sources = {
    "WHO": (
        "https://www.who.int/emergencies/disease-outbreak-news",
        "https://www.who.int/api/emergencies/diseaseoutbreaknews?%24top=15&%24orderby=PublicationDate%20desc",
    ),
    "US CDC": (
        "https://www.cdc.gov/media/releases/index.html",
        "https://www.cdc.gov/media/collections/media-releases.static.json",
    ),
    "CDC HAN": (
        "https://www.cdc.gov/han/php/notices/index.html",
        "https://www.cdc.gov/han/php/modules/han-archive.static.json",
    ),
    "UNICEF": ("https://www.unicef.org/press-centre", None),
    "Africa CDC": ("https://africacdc.org/news/", None),
}


def parse(name, body):
    if name == "WHO":
        for x in json.loads(body)["value"]:
            yield x["Title"], x["PublicationDate"][:10], sources[name][
                0
            ] + "/item/" + x["UrlName"]
    elif name in ("US CDC", "CDC HAN"):
        for x in json.loads(body)["response"]["docs"]:
            if x.get("cdc_article_date_dt"):
                yield x["title_txt"], x["cdc_article_date_dt"][:10], x["permalink"]
    else:
        path = "/news-item/" if name == "Africa CDC" else "/press-releases/"
        for a in BeautifulSoup(body, "html.parser").select(f'a[href*="{path}"]'):
            title = a.get_text(" ", strip=True)
            if len(title) < 15:
                continue
            for parent in list(a.parents)[:5]:
                if len(set(i["href"] for i in parent.select(f'a[href*="{path}"]'))) > 1:
                    break
                m = re.search(
                    r"\b\d{1,2} [A-Za-z]+ 20\d\d\b", " ".join(parent.stripped_strings)
                )
                if m:
                    yield title.split(m[0])[0].strip(), datetime.strptime(
                        m[0], "%d %B %Y"
                    ).date().isoformat(), a["href"]
                    break


def collect(name, body, today):
    base = sources[name][0]
    rows = {}
    for title, day, url in parse(name, body):
        url = urljoin(base, url)
        if (
            urlsplit(url).scheme != "https"
            or urlsplit(url).netloc != urlsplit(base).netloc
        ):
            continue
        if datetime.fromisoformat(day).date() > today:
            continue
        rows[url] = dict(source=name, title=" ".join(title.split()), date=day, url=url)
    if not rows:
        raise ValueError("No dated entries")
    return sorted(rows.values(), key=lambda x: x["date"], reverse=True)[:15]


def fetch(name):
    base, feed = sources[name]
    try:
        with urlopen(
            Request(
                feed or base,
                headers={"User-Agent": "HealthImprintsGlobalHealthWatch/0.1"},
            ),
            timeout=25,
        ) as r:
            return collect(
                name,
                r.read(8000000).decode("utf-8-sig"),
                datetime.now(timezone.utc).date(),
            )
    except Exception as exc:
        print(name, type(exc).__name__, str(exc)[:100])
        return []


def changes(rows, seen):
    for r in rows:
        old = seen.get(r["url"])
        seen[r["url"]] = r["title"]
        yield dict(
            r,
            flag=(
                ("Updated listing" if old != r["title"] else "")
                if old is not None
                else "New listing"
            ),
        )


def main():
    now = datetime.now(timezone.utc)
    state = Path("history.json")
    hist = json.loads(state.read_text()) if state.exists() else {}
    status = []
    cards = []
    ok = 0
    with ThreadPoolExecutor(4) as pool:
        for name, items in zip(sources, pool.map(fetch, sources)):
            entry = hist.setdefault(name, {"seen": {}, "rows": []})
            first = not entry["seen"]
            if items:
                ok += 1
                entry["rows"] = items
            label = "Unavailable"
            if items:
                age = (
                    now.date() - datetime.fromisoformat(items[0]["date"]).date()
                ).days
                label = (
                    "Latest " + items[0]["date"]
                    if age <= 30
                    else "Older • " + items[0]["date"]
                )
            elif entry["rows"]:
                label = "Cached only"
            status.append(
                f'<a href="{sources[name][0]}" class="{"warn" if not items or age>30 else ""}">{name}<small>{label}</small></a>'
            )
            for r in changes(entry["rows"], entry["seen"]):
                if first:
                    r["flag"] = ""
                if not items:
                    r["flag"] = "Cached"
                cards.append(r)
    cards.sort(key=lambda r: r["date"], reverse=True)

    def card(r):
        return '<article data-source="{source}" data-change="{flag}"><b>{source}</b> &nbsp; {date} <em>{flag}</em><h2><a href="{url}">{title}</a></h2></article>'.format(
            **{k: escape(v) for k, v in r.items()}
        )

    page = (
        Path("template.html")
        .read_text(encoding="utf8")
        .replace("@time", now.strftime("%d %B %Y · %H:%M UTC"))
        .replace("@status", "".join(status))
        .replace("@cards", "".join(map(card, cards)))
    )
    Path("index.html").write_text(page, encoding="utf8")
    state.write_text(
        json.dumps(hist, indent=2, ensure_ascii=False, sort_keys=True), encoding="utf8"
    )
    print(
        ok,
        "of",
        len(sources),
        "listings fetched.",
        len(cards),
        "items including any cached entries.",
    )
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
