from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class NewsletterArticle:
    title: str
    url: str
    sponsored: bool
    text: str


@dataclass(frozen=True)
class NewsletterIssue:
    source: str
    date: date
    articles: tuple[NewsletterArticle, ...]
