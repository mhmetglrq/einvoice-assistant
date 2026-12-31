from decimal import Decimal

from einvoice_assistant.models.invoice import Invoice
from einvoice_assistant.validation.issues import IssueCode, ValidationIssue

TOLARANCE = Decimal("0.01")


def check_vat_total(invoice: Invoice) -> list[ValidationIssue]:
    expected = sum((line.vat_amount for line in invoice.lines), Decimal("0.00"))

    if abs(expected - invoice.vat_total) <= TOLARANCE:
        return []
    return [
        ValidationIssue(
            code=IssueCode.VAT_TOTAL_MISMATCH,
            message="VAT total does not match the sum of line VAT amounts",
            expected=expected,
            actual=invoice.vat_total,
        )
    ]


def check_net_total(invoice: Invoice) -> list[ValidationIssue]:
    expected = sum((line.net_amount for line in invoice.lines), Decimal("0.00"))

    if abs(expected - invoice.net_total) <= TOLARANCE:
        return []
    return [
        ValidationIssue(
            code=IssueCode.NET_TOTAL_MISMATCH,
            message="Net total does not match the sum of line net amounts",
            expected=expected,
            actual=invoice.net_total,
        )
    ]


def check_payable_total(invoice: Invoice) -> list[ValidationIssue]:
    expected = invoice.net_total + invoice.vat_total

    if abs(expected - invoice.payable_total) <= TOLARANCE:
        return []
    return [
        ValidationIssue(
            code=IssueCode.PAYABLE_TOTAL_MISMATCH,
            message="Payable total does not match the sum of net and VAT totals",
            expected=expected,
            actual=invoice.payable_total,
        )
    ]


RULES = [
    check_vat_total,
    check_net_total,
    check_payable_total,
]


def validate_invoice(invoice: Invoice) -> list[ValidationIssue]:
    return [issue for rule in RULES for issue in rule(invoice)]
