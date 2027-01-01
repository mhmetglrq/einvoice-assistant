from decimal import Decimal

from einvoice_assistant.models.invoice import Invoice
from einvoice_assistant.validation.issues import IssueCode, ValidationIssue
from einvoice_assistant.validation.tax_id import is_valid_tax_id

TOLERANCE = Decimal("0.01")

PLACEHOLDER_CUSTOMER_TAX_IDS = frozenset(
    {
        "11111111111",  # final consumer who did not share a TCKN
        "2222222222",  # foreign customer without a Turkish tax ID
    }
)


def check_vat_total(invoice: Invoice) -> list[ValidationIssue]:
    expected = sum((line.vat_amount for line in invoice.lines), Decimal("0.00"))

    if abs(expected - invoice.vat_total) <= TOLERANCE:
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

    if abs(expected - invoice.net_total) <= TOLERANCE:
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

    if abs(expected - invoice.payable_total) <= TOLERANCE:
        return []
    return [
        ValidationIssue(
            code=IssueCode.PAYABLE_TOTAL_MISMATCH,
            message="Payable total does not match the sum of net and VAT totals",
            expected=expected,
            actual=invoice.payable_total,
        )
    ]


def check_tax_ids(invoice: Invoice) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []

    for role, party in {
        "supplier": invoice.supplier,
        "customer": invoice.customer,
    }.items():
        # in: kümede var mı? C#'taki Contains.
        is_placeholder = (
            role == "customer" and party.tax_id in PLACEHOLDER_CUSTOMER_TAX_IDS
        )
        # continue: bu tarafı geç, sıradakine bak.
        if is_placeholder or is_valid_tax_id(party.tax_id):
            continue
        # append = List.Add
        issues.append(
            ValidationIssue(
                code=IssueCode.INVALID_TAX_ID,
                message=f"The {role} tax ID is not a valid VKN or TCKN.",
                field=f"{role}.tax_id",
            )
        )

    return issues


RULES = [
    check_vat_total,
    check_net_total,
    check_payable_total,
    check_tax_ids,
]


def validate_invoice(invoice: Invoice) -> list[ValidationIssue]:
    return [issue for rule in RULES for issue in rule(invoice)]
