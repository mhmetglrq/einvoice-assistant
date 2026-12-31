from decimal import Decimal
from pathlib import Path

import pytest

from einvoice_assistant.models.invoice import Invoice
from einvoice_assistant.parser.ubl import parse_invoice
from einvoice_assistant.validation.issues import IssueCode
from einvoice_assistant.validation.rules import validate_invoice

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

    codes = [issue.code for issue in validate_invoice(broken)]

    assert codes == [IssueCode.PAYABLE_TOTAL_MISMATCH]

def test_one_kurus_difference_is_allowed(invoice: Invoice) -> None:
    broken = invoice.model_copy(update={"payable_total": Decimal("1700.01")})

    codes = [issue.code for issue in validate_invoice(broken)]

    assert codes == []