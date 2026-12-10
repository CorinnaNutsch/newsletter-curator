"""Parser for the Data Elixir newsletter template."""

import re
from datetime import date, datetime
from typing import NamedTuple

from bs4 import BeautifulSoup, Tag

from newsletter_curator.domain.parsed_email import NewsletterArticle, NewsletterIssue

SOURCE = "Data Elixir"
SPONSORED_LABEL = "// sponsored"
AD_FOOTER_PREFIX = "*Message from this week's sponsor"
PUBLISH_DATE_PATTERN = re.compile(r"^\s*[A-Z][a-z]+ \d{1,2}, \d{4}\s*$")


class _BodyParts(NamedTuple):
    text: str
    footer: str


def parse_email(raw_html: str) -> NewsletterIssue:
    """Parse the decoded HTML of one issue. Raise ValueError if the template doesn't match."""
    soup = BeautifulSoup(raw_html, "html.parser")
    parsed_headings = (_parse_article(heading) for heading in soup.find_all("h3"))
    articles = [article for article in parsed_headings if article is not None]
    if not articles:
        raise ValueError("No articles found")
    return NewsletterIssue(source=SOURCE, date=_parse_publish_date(soup), articles=tuple(articles))


def _parse_publish_date(soup: BeautifulSoup) -> date:
    date_text = soup.find(string=PUBLISH_DATE_PATTERN)
    if date_text is None:
        raise ValueError("No publish date found")
    return datetime.strptime(date_text.strip(), "%B %d, %Y").date()


def _parse_article(heading: Tag) -> NewsletterArticle | None:
    """Return the article under this heading, or None if the block is an ad."""
    title = _normalize_whitespace(heading.get_text())
    link = heading.find("a")
    title_row = heading.find_parent("tr")
    body_row = title_row.find_next_sibling("tr") if title_row else None
    body = body_row.find("div") if body_row else None
    if link is None or body is None:
        raise ValueError(f"Unexpected article layout: {title!r}")

    parts = _split_body(body)
    if parts.footer.startswith(AD_FOOTER_PREFIX):
        return None

    return NewsletterArticle(
        title=title,
        url=str(link["href"]),
        sponsored=parts.footer == SPONSORED_LABEL,
        text=parts.text,
    )


def _split_body(body: Tag) -> _BodyParts:
    """Split the body into its text and its italic footer (author, sponsor label or ad note).

    The footer is removed from the tree, so the text does not contain it.
    """
    italics = body.find_all("i")
    footer = italics[-1].extract().get_text() if italics else ""
    text = body.get_text()  # must run after the extract above
    return _BodyParts(text=_normalize_whitespace(text), footer=_normalize_whitespace(footer))


def _normalize_whitespace(text: str) -> str:
    return " ".join(text.split())
