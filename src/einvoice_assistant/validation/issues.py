from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel


class IssueCode(StrEnum):
    NET_TOTAL_MISMATCH = "NET_TOTAL_MISMATCH"
    VAT_TOTAL_MISMATCH = "VAT_TOTAL_MISMATCH"
    PAYABLE_TOTAL_MISMATCH = "PAYABLE_TOTAL_MISMATCH"


class ValidationIssue(BaseModel):
    code: IssueCode
    message: str
    expected: Decimal
    actual: Decimal
