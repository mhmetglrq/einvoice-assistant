# E-Invoice Assistant

An API that validates Turkish e-invoices (UBL-TR XML) and explains what is wrong with them in plain language, with sources.

> **Status:** early development. The project skeleton is in place; the features below are being built in the order shown in the [roadmap](#roadmap).

## Why

When an e-invoice is rejected, the reason is often a short technical message that an accountant cannot act on. This project aims to answer two questions:

1. **What is wrong with this invoice?**
2. **Why is it wrong, and how do I fix it?**

## Design principle

**Code validates, the model explains.**

Totals, VAT and tax ID checks are deterministic Python rules covered by tests. The language model never calculates or decides whether an invoice is valid. It only turns the results into a clear explanation, grounded in official guidelines.

This also means validation keeps working when the AI provider is down.

## Planned architecture

```mermaid
flowchart LR
    A[UBL-TR XML] --> B[Parser]
    B --> C[Invoice model]
    C --> D[Validation rules]
    D --> E[Error codes]
    E --> F[AI agent]
    G[(Guidelines)] --> F
    F --> H[Explanation with sources]
```

## Planned API

| Endpoint | Purpose | Uses AI |
|---|---|---|
| `POST /invoices/validate` | Returns a list of errors with stable codes | No |
| `POST /invoices/explain` | Explains the errors in Turkish or English, with sources | Yes |

Example validation response:

```json
{
  "is_valid": false,
  "errors": [
    {
      "code": "VAT_TOTAL_MISMATCH",
      "message": "The VAT total does not match the sum of the invoice lines.",
      "expected": "200.00",
      "actual": "180.00"
    }
  ]
}
```

Error codes are designed to stay stable, so any ERP system can integrate over HTTP, whatever language it is written in.

## Tech stack

**In use:** Python, uv, Pydantic, lxml, pytest

**Planned:** FastAPI, Pydantic AI, PostgreSQL with pgvector, Docker

## Project structure

Target layout:

```text
src/einvoice_assistant/
  models/       # Invoice, Party, InvoiceLine
  parser/       # XML to Invoice
  validation/   # rules and error codes
  agent/        # tools and prompts
  api/          # FastAPI endpoints
tests/
samples/        # fictional invoices only
```

## Getting started

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/mhmetglrq/einvoice-assistant.git
cd einvoice-assistant
uv sync
```

## Roadmap

- [x] Project setup
- [ ] Parse UBL-TR XML into typed models
- [ ] Validate totals, VAT, tax IDs and required fields
- [ ] Agent with `validate_invoice` and `search_guidelines` tools
- [ ] Retrieval over official guidelines, with citations
- [ ] Evals using deliberately broken invoices
- [ ] REST API with API keys and usage quotas
- [ ] Web demo and deployment

## Privacy

Invoices contain personal and commercial data, so the service is designed to:

- not store uploaded XML by default
- mask tax IDs and party names before anything is sent to a language model

All invoices in this repository are fictional.

## Disclaimer

This is an independent project. It is not affiliated with or endorsed by the Turkish Revenue Administration (GİB), and it does not provide tax or legal advice.

## Author

**Mehmet Güler** · [GitHub](https://github.com/mhmetglrq) · [LinkedIn](https://www.linkedin.com/in/mehmetgulereng)