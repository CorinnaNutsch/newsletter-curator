import json
from datetime import date
from pathlib import Path

import pytest

from newsletter_curator.adapters.email_parser import parse_email
from newsletter_curator.domain.parsed_email import NewsletterArticle, NewsletterIssue

DATA_DIR = Path(__file__).parent / "fixtures/dataelixir/"


@pytest.fixture
def raw_html() -> str:
    return (DATA_DIR / "issue_1.html").read_text(encoding="utf-8")


@pytest.fixture
def expected_issue() -> NewsletterIssue:
    items = json.loads((DATA_DIR / "issue_1_expected.json").read_text(encoding="utf-8"))
    articles = [
        NewsletterArticle(
            title=item["title"],
            url=item["url"],
            sponsored=item["sponsored"],
            text=item["text"],
        )
        for item in items
    ]
    # source and date are the same on every item, so the first one is enough
    return NewsletterIssue(
        source=items[0]["source"],
        date=date.fromisoformat(items[0]["date"]),
        articles=articles,
    )


def test_complete_item_list_retrieved(raw_html: str) -> None:
    parsed_issue = parse_email(raw_html)
    assert len(parsed_issue.articles) == 10


def test_full_comparison_match(raw_html: str, expected_issue: NewsletterIssue) -> None:
    parsed_issue = parse_email(raw_html)
    assert parsed_issue == expected_issue


def test_raise_valueerror_for_html_without_articles() -> None:
    raw_html = ""
    with pytest.raises(ValueError, match="No articles found"):
        parse_email(raw_html)


def _article_block(title: str, footer: str) -> str:
    """One block in the Data Elixir layout: heading row, then text row with an italic footer."""
    return (
        f'<table><tr><td><h3><a href="https://example.com/article">{title}</a></h3></td></tr>'
        f"<tr><td><div>Text about {title}.<br><i>{footer}</i></div></td></tr></table>"
    )


def _issue_html(*article_blocks: str) -> str:
    """A minimal issue: the publish date, then the given blocks."""
    return f"<html><body><div>March 9, 2027</div>{''.join(article_blocks)}</body></html>"


def test_sponsor_ad_block_is_skipped() -> None:
    raw_html = _issue_html(
        _article_block("Real Article", "by Jane Doe"),
        _article_block("Buy Our Tool", "*Message from this week's sponsor: Acme"),
    )
    parsed_issue = parse_email(raw_html)
    assert [article.title for article in parsed_issue.articles] == ["Real Article"]


def test_sponsored_article_is_flagged() -> None:
    raw_html = _issue_html(
        _article_block("Normal Article", "by Jane Doe"),
        _article_block("Sponsored Article", "// sponsored"),
    )
    parsed_issue = parse_email(raw_html)
    assert {article.title: article.sponsored for article in parsed_issue.articles} == {
        "Normal Article": False,
        "Sponsored Article": True,
    }
