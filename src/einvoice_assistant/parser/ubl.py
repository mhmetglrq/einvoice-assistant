from lxml import etree
from pydantic import ValidationError

from einvoice_assistant.models.invoice import Invoice, InvoiceLine, Party

NS = {
    "cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2",
    "cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2",
}

class InvoiceParseError(ValueError):
    pass

def _text(node: etree._Element, path: str) -> str:
    value = node.findtext(path, namespaces=NS)

    if value is None or not value.strip():
        raise InvoiceParseError(f"Missing or empty value for path: {path}")

    return value.strip()

def _parse_party(root: etree._Element, tag:str) -> Party:
    party = root.find(f"cac:{tag}/cac:Party", namespaces=NS)
    if party is None:
        raise InvoiceParseError(f"Missing {tag} Party element")

    return Party(
        tax_id=_text(party, "cac:PartyIdentification/cbc:ID"),
        name=_text(party, "cac:PartyName/cbc:Name")
    )

def _parse_line(node: etree._Element) -> InvoiceLine:
    return InvoiceLine.model_validate(
        {
            "line_id": _text(node,"cbc:ID"),
            "name": _text(node,"cac:Item/cbc:Name"),
            "quantity": _text(node,"cbc:InvoicedQuantity"),
            "unit_price": _text(node,"cac:Price/cbc:PriceAmount"),
            "net_amount": _text(node,"cbc:LineExtensionAmount"),
            "vat_rate": _text(node,"cac:TaxTotal/cac:TaxSubtotal/cbc:Percent"),
            "vat_amount": _text(node,"cac:TaxTotal/cbc:TaxAmount")
        }
    )

def parse_invoice(xml: bytes) -> Invoice:

    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    try: 
        root = etree.fromstring(xml, parser=parser)
    except etree.XMLSyntaxError as error:
        raise InvoiceParseError(f"Invalid XML: {error}") from error

    try: 
        return Invoice.model_validate(
            {
                "number" : _text(root,"cbc:ID"),
                "supplier": _parse_party(root, "AccountingSupplierParty"),
                "lines": [_parse_line(n) for n in root.findall("cac:InvoiceLine", namespaces=NS)],
                "uuid": _text(root,"cbc:UUID"),
                "issue_date": _text(root,"cbc:IssueDate"),
                "currency": _text(root,"cbc:DocumentCurrencyCode"),
                "customer": _parse_party(root, "AccountingCustomerParty"),
                "net_total": _text(root,"cac:LegalMonetaryTotal/cbc:LineExtensionAmount"),
                "vat_total": _text(root,"cac:TaxTotal/cbc:TaxAmount"),
                "payable_total": _text(root,"cac:LegalMonetaryTotal/cbc:PayableAmount")
            }
        )
    except ValidationError as error:
        raise InvoiceParseError(f"Validation error: {error}") from error