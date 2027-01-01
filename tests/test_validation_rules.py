from decimal import Decimal
from pathlib import Path

import pytest

from einvoice_assistant.models.invoice import Invoice, Party
from einvoice_assistant.parser.ubl import parse_invoice
from einvoice_assistant.validation.issues import IssueCode
from einvoice_assistant.validation.rules import (
    check_tax_ids,
    validate_invoice,
)
from einvoice_assistant.validation.tax_id import is_valid_tax_id, is_valid_vkn

SAMPLE = Path(__file__).parent.parent / "samples" / "valid_invoice.xml"


@pytest.fixture
def invoice() -> Invoice:
    return parse_invoice(SAMPLE.read_bytes())


def test_valid_invoice_has_no_issues(invoice: Invoice) -> None:
    assert validate_invoice(invoice) == []


def test_wrong_vat_total_is_reported(invoice: Invoice) -> None:
    broken = invoice.model_copy(update={"vat_total": Decimal("180.00")})

    codes = [issue.code for issue in validate_invoice(broken)]

    assert codes == [IssueCode.VAT_TOTAL_MISMATCH, IssueCode.PAYABLE_TOTAL_MISMATCH]


def test_wrong_net_total_is_reported(invoice: Invoice) -> None:
    broken = invoice.model_copy(update={"net_total": Decimal("1400.00")})

    codes = [issue.code for issue in validate_invoice(broken)]

    assert codes == [IssueCode.NET_TOTAL_MISMATCH, IssueCode.PAYABLE_TOTAL_MISMATCH]


def test_wrong_payable_total_is_reported(invoice: Invoice) -> None:
    broken = invoice.model_copy(update={"payable_total": Decimal("1600.00")})

    issues = validate_invoice(broken)
    assert len(issues) == 1
    assert issues[0].code == IssueCode.PAYABLE_TOTAL_MISMATCH
    assert issues[0].expected == Decimal("1700.00")
    assert issues[0].actual == Decimal("1600.00")


def test_one_kurus_difference_is_allowed(invoice: Invoice) -> None:
    broken = invoice.model_copy(update={"payable_total": Decimal("1700.01")})

    codes = [issue.code for issue in validate_invoice(broken)]

    assert codes == []


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("1234567890", True),
        ("0123456789", True),
        ("1234567891", False),
        ("123", False),
        ("12345abc90", False),
    ],
)
def test_vkn(value: str, expected: bool) -> None:
    assert is_valid_vkn(value) == expected


@pytest.mark.parametrize(
    ("tax_id"),
    [
        ("11111111111"),
        ("2222222222"),
    ],
)
def test_placeholder_tax_ids_are_allowed(invoice: Invoice, tax_id: str) -> None:
    sample = invoice.model_copy(update={"customer": Party(tax_id=tax_id, name="Test")})
    assert check_tax_ids(sample) == []


def test_placeholder_tax_id_is_rejected_for_supplier(invoice: Invoice) -> None:
    sample = invoice.model_copy(
        update={"supplier": Party(tax_id="11111111111", name="Test")}
    )
    issues = check_tax_ids(sample)
    assert len(issues) == 1
    assert issues[0].field == "supplier.tax_id"


@pytest.mark.parametrize(
    ("tckn", "expected"),
    [
        ("10000000146", True),
        ("10000000147", False),
        ("01234567890", False),
    ],
)
def test_tckn(tckn: str, expected: bool) -> None:
    assert is_valid_tax_id(tckn) == expected
