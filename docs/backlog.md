# Backlog

Concrete coding tasks. Design decisions live in [`design.md`](design.md) and [`adr/`](adr/). Learning goals, reading and the roadmap are kept outside the repo.

Only the current sprint is planned. All other open tasks are in the backlog below, sorted by topic, with no sprint or date. When a sprint ends, unfinished tasks go back to the backlog or into the next sprint. Sprints are one week, Saturday to Friday.

## Current sprint: 3 (5–11 Dec)
About 3 h a day, Sun 6 to Fri 11, Wednesday included: **~18 h**. Saturday 5 Dec had no coding. Sprint 2 work is carried over, so deduplication, labels and the baseline move to the next sprint (see the topics below). Learning side: Obsidian sprint note.

Order matters: the parser is landed before it is validated on a second issue, and the forward format is decided before the decode step.

### Must
- [x] **Land the Data Elixir parser** (committed and pushed on `email-parser`; 7 tests, mypy and ruff green). Done when: the PR is open, tests, mypy and ruff are green, and I can explain every function without notes (2.5–3.5 h). Steps:
  - [x] Commit in small steps: dependency (`pyproject.toml`, `uv.lock`), then the parser
  - [x] Run `backlog-check` on the issue 1 fixture, including the leak search (10 Dec: clean, only `example.com` links and addresses)
  - [x] Read the parser line by line and mark every line I cannot explain (11 Dec: explained every function; corrected: `_split_body` still uses `extract()` and changes the soup tree)
  - [x] Own tests: HTML without articles raises `ValueError`; the ad block is not an article; the sponsored article has `sponsored=True`; plus missing date and unexpected layout
  - [x] Break one rule on purpose and see which test fails; if none does, a test is missing (11 Dec: `SPONSORED_LABEL` changed, caught by 3 tests. Not tried yet: `italics[-1]` → `italics[0]`, likely no test catches it)
  - [x] Refactor (names, function size) after `clean-code-review`: tests, no hidden mutation, frozen domain objects, modules renamed. The error policy moved to the Parser topic below
  - [x] Open the PR
- [ ] **IMAP smoke test** (throwaway, not the adapter): `.env` in the repo root, then step 6 of [`setup-imap.md`](setup-imap.md), read-only. Done when: it prints the message count. Then decide how to forward more issues (inline loses the original headers; forward as attachment keeps them) and forward 2 test mails to see what arrives (30–60 min). **Moves to Sprint 4** (10 Dec): not blocking, the decode step works on the local `.eml` files. The forward format only changes how forwarded mails are unwrapped later
- [x] **Validate Data Elixir on issue 2.** Write its scrubbed fixture and the expected items first, before running the parser. Source: `data/newsletter_spike/raw_emails/dataelixir_596.eml`. Split (10 Dec): Claude prepares the fixture and the expected items without running the parser; I spot-check the expected items against the original before the first parser run. Done when: the result is checked against its gold set, and every failing rule is listed as template-specific or not. Fix each one test-first (1.5–2.5 h). 11 Dec: passes with no parser change, gold-set tests now parametrized over both issues. No failing rules; issue 2 added `<h1>` sections, link text in the body and a zero-padded date
- [ ] **Decode step:** raw mail → decoded HTML, with its own test (see [design](design.md), section 12). Use a small synthetic `.eml` with made-up content, never a real mail. Done when: the test passes and the parser gets the HTML it expects (2–3 h). Then run it on `dataelixir_596.eml` and compare with the fixture's decoded working copy

### Stretch
- [ ] URL canonicalization, test-first, with made-up URLs and no network. Redirect resolving and duplicate detection stay in the backlog (1.5–2.5 h)
- [ ] Check whether Data Science Weekly and True Positive Weekly share the Data Elixir template. Check only (30 min)

## Open tasks by topic

### Parser
One source at a time: build against issue 1's gold set, then validate on the held-out issue 2. Output is raw mail → items (title, url, source, date, text). Tests first.

- [ ] Decode step: raw mail → decoded HTML, with its own test (see [design](design.md), section 12)
- [ ] Error policy for unexpected layouts (from the parser review). Now any `<h3>` without a link or body row makes the whole issue fail, and all errors are plain `ValueError`. Decide strict (fail) or lenient (skip and log) (issue 2 gave no evidence either way: it had no bad layout), write the choice in [design](design.md), and consider a custom `TemplateMismatchError(ValueError)`. Change `test_heading_without_link_raises` first if the policy changes (1–1.5 h)
- [ ] Data Science Weekly parser: first check whether it shares a template. Done when: validated on issue 2
- [ ] True Positive Weekly parser: first check whether it shares a template. Done when: validated on issue 2

### Deduplication and grouping
Links are per-subscriber tracking redirects, so they have to be resolved first (see [ADR 0001](adr/0001-item-unit.md)).

- [ ] URL canonicalization and duplicate detection, with tests
- [ ] Cross-newsletter grouping: one canonical article with the list of newsletters that link it, and a count of **distinct sources**
- [ ] Count the overlap between sources (title join across the labeled links) and summarize the link mix ([data spike](data-spike.md), step 4)

### Data and baseline
- [ ] Export about 3 months of old newsletters, keeping the original headers. Keep the raw mail out of git
- [ ] Feedback table and a first manual labeling session (~100 items). Read/starred flags are per issue, so use them only for a per-source open rate, not as item labels
- [ ] Baseline: recency plus distinct-source count, with per-source open rate as a side feature. Evaluate with a **time-based split**

### Ranking model
- [ ] Embedding ranker (content-based, own feedback as labels) that beats the baseline on the time-based split. Done when: the margin and its uncertainty are known
- [ ] Topic clustering: embed title and text, group similar articles from different newsletters. Check with ~30 hand-labeled pairs (same topic or not). Use cluster size as a "trending" signal, with one digest entry per cluster
- [ ] Cold start: new sources and new items without feedback
- [ ] Optional: public news dataset (MIND small). Check its license and keep it in `data/`. Use it to test the evaluation code, and as a benchmark if the own labeled data is too small

### GenAI and evals
- [ ] LLM summaries and topic tags with structured output, behind an adapter
- [ ] Golden set (~30 items) and a measured prompt change
- [ ] Compare LLM ranker, embedding ranker and hybrid: same time-based split and metrics, plus cost and latency
- [ ] Decision note: when ML, when an LLM, when both

### Bandit and feedback loop
- [ ] Bandit for exploring new sources and topics, tested in an offline replay
- [ ] Bandit on real feedback, logging every decision for later offline evaluation
- [ ] Re-evaluate the rankers on real feedback

### Architecture, API and containers
- [ ] Architecture sketch: layers and entities, drawn (also optional in the current sprint)
- [ ] Refactor into layers: the core imports no framework, API client or database
- [ ] FastAPI: `/digest` and `/feedback` (👍/👎)
- [ ] Containerfile (hand-written); the app runs in Podman
- [ ] Optional: dev container, after the first Containerfile

### CI/CD and production
- [ ] CI: ruff, type check, tests and container build on every push
- [ ] Eval suite in CI on a small golden set
- [ ] Decide whether and where to deploy (Fly.io, Cloud Run, VPS, or stay local). Create an account only after deciding
- [ ] Daily digest delivered automatically, with 👍/👎. Done when: it runs for 3 days without manual steps
- [ ] Optional: add 1–2 external sources (RSS, arXiv or HN)

### Docs and sharing
- [ ] README and architecture diagram

## Blocked or parked
- [ ] **IMAP access (set up, untested; smoke test in Sprint 3):** app password stored in an environment variable, see [`setup-imap.md`](setup-imap.md). The parser does not depend on it. If switching to the Gmail API later: OAuth `gmail.readonly`, and publish the app "In production" so the refresh token does not expire after 7 days
- [ ] **Podman machine and first container (parked):** on 2026-11-23, `podman machine init` worked but `start` failed (`vfkit exited unexpectedly`). Podman 5.6.2, Intel Mac (i7-1068NG7, AVX-512), default Fedora CoreOS image (kernel 6.15.10): the guest logs an xsave warning at boot, hangs, and SSH never comes up. Ideas: an older machine image (`podman machine init --image ...`), a newer Podman, or Colima/Lima

## Done

### Sprint 2
- [x] Data Elixir issue 1: scrubbed fixture and expected items in `tests/fixtures/dataelixir/` (leak search done in Sprint 3, 10 Dec)
- [x] First failing parser test, then a parser draft that passes it. Parser review, commit and PR moved to Sprint 3

### Sprint 1
- [x] Repo with uv, ruff, pytest and pre-commit
- [x] Type checker (mypy, strict)

### Sprint 0
- [x] Design: vision, user stories, scope, data flow, digest mock, metrics, open questions ([`design.md`](design.md))
- [x] Data spike and item-unit decision ([`data-spike.md`](data-spike.md), [ADR 0001](adr/0001-item-unit.md)). The skim of other source types was skipped on purpose
- [x] Fixture approach decided ([`design.md`](design.md), section 12)
- [x] Newsletter mailbox and source list set up; LLM API key with a spending limit; GitHub repo; Podman and Claude Code installed
