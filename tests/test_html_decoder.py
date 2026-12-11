import pytest

from newsletter_curator.adapters.html_decoder import decode_email_to_html

# Synthetic mails, made-up content. The bytes are ASCII only: everything non-ASCII
# is quoted-printable (=E2=80=99 is ’, =C3=B6 is ö, =3D is "="), and a trailing
# "=" is a soft line break. The plain-text part comes first, so the test also
# proves the HTML part is chosen over it.


@pytest.fixture
def raw_email() -> bytes:
    return b"""\
From: Example Weekly <news@example.com>
To: reader@example.com
Subject: Example Weekly - Issue 1
Date: Tue, 06 Apr 2027 18:00:00 +0000
MIME-Version: 1.0
Content-Type: multipart/alternative; boundary="BOUNDARY"

--BOUNDARY
Content-Type: text/plain; charset="utf-8"
Content-Transfer-Encoding: quoted-printable

Plain text version. It=E2=80=99s not the HTML.
--BOUNDARY
Content-Type: text/html; charset="utf-8"
Content-Transfer-Encoding: quoted-printable

<html><body><h3><a href=3D"https://example.com/article">It=E2=80=99s a M=C3=
=B6bius test</a></h3><div>This line is long, so the sender wrapped it with =
a soft line break.</div></body></html>
--BOUNDARY--
"""


@pytest.fixture
def expected_html() -> str:
    # No trailing newline: the line break before "--BOUNDARY" belongs to the boundary.
    return (
        '<html><body><h3><a href="https://example.com/article">It’s a Möbius test</a></h3>'
        "<div>This line is long, so the sender wrapped it with a soft line break.</div>"
        "</body></html>"
    )


@pytest.fixture
def email_without_html() -> bytes:
    return b"""\
From: Example Weekly <news@example.com>
To: reader@example.com
Subject: Plain text only
MIME-Version: 1.0
Content-Type: text/plain; charset="utf-8"

No HTML here.
"""


def test_html_part_is_decoded(raw_email: bytes, expected_html: str) -> None:
    decoded_html = decode_email_to_html(raw_email)
    assert decoded_html == expected_html


def test_email_without_html_raises(email_without_html: bytes) -> None:
    with pytest.raises(ValueError, match="Email does not contain HTML part"):
        decode_email_to_html(email_without_html)
