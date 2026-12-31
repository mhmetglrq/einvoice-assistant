from decimal import Decimal
from pathlib import Path

import pytest

from einvoice_assistant.parser.ubl import InvoiceParseError, parse_invoice

SAMPLE = Path(__file__).parent.parent / "samples" / "valid_invoice.xml"


@pytest.fixture
def sample_xml() -> bytes:
    return SAMPLE.read_bytes()


def test_parses_totals(sample_xml: bytes) -> None:
    invoice = parse_invoice(sample_xml)

    assert invoice.net_total == Decimal("1500.00")
    assert invoice.vat_total == Decimal("200.00")
    assert invoice.payable_total == Decimal("1700.00")


def test_missing_field_names_the_field(sample_xml: bytes) -> None:
    broken = sample_xml.replace(
        b"<cbc:DocumentCurrencyCode>TRY</cbc:DocumentCurrencyCode>", b""
    )
    with pytest.raises(InvoiceParseError, match="DocumentCurrencyCode"):
        parse_invoice(broken)


def test_parses_lines(sample_xml: bytes) -> None:
    invoice = parse_invoice(sample_xml)

    assert len(invoice.lines) == 2
    assert invoice.lines[0].vat_rate == Decimal("20.00")
    assert invoice.lines[1].vat_rate == Decimal("10.00")


def test_rejects_invalid_xml() -> None:
    with pytest.raises(InvoiceParseError, match="Invalid XML"):
        parse_invoice(b"<Invoice>")


def test_rejects_invalid_amount(sample_xml: bytes) -> None:
    broken = sample_xml.replace(
        b">1700.00<",
        b">abc<",
    )
    assert broken != sample_xml
    with pytest.raises(InvoiceParseError, match="payable_total"):
        parse_invoice(broken)
