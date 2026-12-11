import json
from datetime import date
from pathlib import Path

import pytest

from newsletter_curator.adapters.parsers.dataelixir import parse_issue
from newsletter_curator.domain.newsletter import NewsletterArticle, NewsletterIssue

DATA_DIR = Path(__file__).parent / "fixtures/dataelixir/"
PUBLISH_DATE_LINE = "<div>March 9, 2027</div>"


@pytest.fixture(params=["issue_1", "issue_2"])
def issue_name(request: pytest.FixtureRequest) -> str:
    """Each real issue in the gold set; tests using it run once per issue."""
    return str(request.param)


@pytest.fixture
def raw_html(issue_name: str) -> str:
    return (DATA_DIR / f"{issue_name}.html").read_text(encoding="utf-8")


@pytest.fixture
def expected_issue(issue_name: str) -> NewsletterIssue:
    items = json.loads((DATA_DIR / f"{issue_name}_expected.json").read_text(encoding="utf-8"))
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
        articles=tuple(articles),
    )


def _article_block(title: str, footer: str) -> str:
    """One block in the Data Elixir layout: heading row, then text row with an italic footer."""
    return (
        f'<table><tr><td><h3><a href="https://example.com/article">{title}</a></h3></td></tr>'
        f"<tr><td><div>Text about {title}.<br><i>{footer}</i></div></td></tr></table>"
    )


def _issue_html(*blocks: str) -> str:
    """A minimal issue: the given blocks in order. Add PUBLISH_DATE_LINE to get a valid issue."""
    return f"<html><body>{''.join(blocks)}</body></html>"


# Real issues (gold set)


def test_real_issue_returns_expected_article_count(
    raw_html: str, expected_issue: NewsletterIssue
) -> None:
    parsed_issue = parse_issue(raw_html)
    assert len(parsed_issue.articles) == len(expected_issue.articles)


def test_real_issue_matches_expected_items(raw_html: str, expected_issue: NewsletterIssue) -> None:
    parsed_issue = parse_issue(raw_html)
    assert parsed_issue == expected_issue


# Template rules


def test_ad_block_is_skipped() -> None:
    raw_html = _issue_html(
        PUBLISH_DATE_LINE,
        _article_block("Real Article", "by Jane Doe"),
        _article_block("Buy Our Tool", "*Message from this week's sponsor: Acme"),
    )
    parsed_issue = parse_issue(raw_html)
    assert [article.title for article in parsed_issue.articles] == ["Real Article"]


def test_sponsored_article_is_flagged() -> None:
    raw_html = _issue_html(
        PUBLISH_DATE_LINE,
        _article_block("Normal Article", "by Jane Doe"),
        _article_block("Sponsored Article", "// sponsored"),
    )
    parsed_issue = parse_issue(raw_html)
    assert {article.title: article.sponsored for article in parsed_issue.articles} == {
        "Normal Article": False,
        "Sponsored Article": True,
    }


# Template mismatch


def test_html_without_articles_raises() -> None:
    with pytest.raises(ValueError, match="No articles found"):
        parse_issue("")


def test_issue_without_publish_date_raises() -> None:
    raw_html = _issue_html(_article_block("Some Article", "by Jane Doe"))
    with pytest.raises(ValueError, match="No publish date found"):
        parse_issue(raw_html)


def test_heading_without_link_raises() -> None:
    # Documents the current strict policy. Review finding 1 may change it to "skip".
    raw_html = _issue_html(
        PUBLISH_DATE_LINE,
        _article_block("Some Article", "by Jane Doe"),
        "<h3>Jobs</h3>",
    )
    with pytest.raises(ValueError, match="Unexpected article layout"):
        parse_issue(raw_html)
