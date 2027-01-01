from pathlib import Path

from pydantic import BaseModel
from pypdf import PdfReader


class GuidelinePage(BaseModel):
    source: str
    page: int
    text: str


def extract_pages(path: Path) -> list[GuidelinePage]:
    reader = PdfReader(path)
    pages: list[GuidelinePage] = []

    for number, page in enumerate(reader.pages, start=1):
        text = " ".join(page.extract_text().split())

        if not text:
            continue

        pages.append(GuidelinePage(source=path.stem, page=number, text=text))

    return pages
