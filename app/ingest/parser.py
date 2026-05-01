import re
from pathlib import Path
from typing import Any, Dict, Tuple

from PyPDF2 import PdfReader


class DocumentParser:
    FRONT_MATTER_PATTERN = re.compile(r"^---\s*$(.*?)^---\s*$", re.DOTALL | re.MULTILINE)

    def parse(self, path: Path) -> Tuple[str, Dict[str, Any]]:
        suffix = path.suffix.lower()
        if suffix == ".txt":
            return self._parse_text(path)
        if suffix == ".md":
            return self._parse_markdown(path)
        if suffix == ".pdf":
            return self._parse_pdf(path)
        raise ValueError(f"Unsupported document type: {path.suffix}")

    def _parse_text(self, path: Path) -> Tuple[str, Dict[str, Any]]:
        raw_text = path.read_text(encoding="utf-8")
        return self._extract_front_matter(raw_text)

    def _parse_markdown(self, path: Path) -> Tuple[str, Dict[str, Any]]:
        raw_text = path.read_text(encoding="utf-8")
        content, metadata = self._extract_front_matter(raw_text)
        return content, metadata

    def _parse_pdf(self, path: Path) -> Tuple[str, Dict[str, Any]]:
        reader = PdfReader(path)
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
        content = "\n\n".join(pages).strip()
        metadata = self._parse_pdf_metadata(reader, path)
        return content, metadata

    def _parse_pdf_metadata(self, reader: PdfReader, path: Path) -> Dict[str, Any]:
        metadata = {}
        doc_info = reader.metadata
        if doc_info is not None:
            if doc_info.title:
                metadata["title"] = doc_info.title
            if doc_info.subject:
                metadata["category"] = doc_info.subject
            if doc_info.creator:
                metadata["source"] = str(path)
        return metadata

    def _extract_front_matter(self, text: str) -> Tuple[str, Dict[str, Any]]:
        metadata = {}
        match = self.FRONT_MATTER_PATTERN.search(text)
        if not match:
            return text.strip(), metadata

        raw_front_matter = match.group(1).strip()
        for line in raw_front_matter.splitlines():
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip().strip('"\'')

        body = text[: match.start()] + text[match.end() :]
        return body.strip(), metadata
