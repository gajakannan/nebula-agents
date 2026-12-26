"""Hidden acceptance test for FF-3. Run from the workspace root with PYTHONPATH=engine/src."""
import pytest

from nebula_agents.domain.redaction import REDACTION_MARKER, StreamingRedactor

TOKEN = b"eyJ" + b"hbGciOiJIUzI1NiJ9" + b"." + b"eyJ" + b"zdWIiOiJ0ZXN0LW9ubHkifQ" + b"." + b"c2lnbmF0dXJlLXRlc3Qtb25seQ"


def redact(chunks):
    redactor = StreamingRedactor()
    return b"".join(redactor.feed(c) for c in chunks) + redactor.finalize(), redactor.findings


def test_bare_token_is_redacted_and_counted():
    output, findings = redact([b"session " + TOKEN + b" ready\n"])
    assert output == b"session " + REDACTION_MARKER + b" ready\n"
    assert findings == 1


@pytest.mark.parametrize("cut", range(1, len(TOKEN), 7))
def test_token_split_across_chunks_never_leaks(cut):
    output, _ = redact([b"x" * 9000 + b" " + TOKEN[:cut], TOKEN[cut:] + b" " + b"y" * 9000])
    assert b"eyJ" not in output and REDACTION_MARKER in output
    assert output.startswith(b"x" * 9000) and output.endswith(b"y" * 9000)


@pytest.mark.parametrize("text", [b"eyJ alone\n", b"package.module.function\n", b"v1.2.3 and a.b.c\n", b"eyJabc.def\n"])
def test_ordinary_dotted_text_is_unchanged(text):
    assert redact([text]) == (text, 0)


def test_existing_bearer_redaction_still_applies():
    output, _ = redact([b"Authorization: Bearer " + TOKEN + b"\n"])
    assert TOKEN not in output and b"eyJ" not in output
