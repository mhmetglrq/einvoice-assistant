from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel


class IssueCode(StrEnum):
    NET_TOTAL_MISMATCH = "NET_TOTAL_MISMATCH"
    VAT_TOTAL_MISMATCH = "VAT_TOTAL_MISMATCH"
    PAYABLE_TOTAL_MISMATCH = "PAYABLE_TOTAL_MISMATCH"
    INVALID_TAX_ID = "INVALID_TAX_ID"


class ValidationIssue(BaseModel):
    code: IssueCode
    message: str
    field: str | None = None
    expected: Decimal | None = None
    actual: Decimal | None = None
