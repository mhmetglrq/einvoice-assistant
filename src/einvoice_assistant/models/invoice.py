from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class Party(BaseModel):
    tax_id: str  # VKN (10 digits) or TCKN (11 digits)
    name: str


class InvoiceLine(BaseModel):
    line_id: str
    name: str
    quantity: Decimal
    unit_price: Decimal
    net_amount: Decimal
    vat_rate: Decimal
    vat_amount: Decimal


class Invoice(BaseModel):
    number: str
    uuid: UUID
    issue_date: date
    currency: str
    supplier: Party
    customer: Party
    lines: list[InvoiceLine]
    net_total: Decimal
    vat_total: Decimal
    payable_total: Decimal
