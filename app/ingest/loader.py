from pathlib import Path
from typing import Iterable

from app.ingest.parser import DocumentParser

SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf"}


class DocumentLoader:
    def __init__(self, source_path: str):
        self.source_path = Path(source_path)
        self.parser = DocumentParser()

    def discover_files(self) -> list[Path]:
        if not self.source_path.exists():
            return []

        if self.source_path.is_dir():
            return [
                path
                for path in self.source_path.rglob("*")
                if path.suffix.lower() in SUPPORTED_EXTENSIONS and path.is_file()
            ]

        if self.source_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            return [self.source_path]

        return []

    def load_documents(self) -> Iterable[dict]:
        for path in self.discover_files():
            text, metadata = self.parser.parse(path)
            relative_path = path.relative_to(self.source_path) if self.source_path.is_dir() else path.name
            category = str(relative_path.parent) if relative_path.parent != Path(".") else None

            metadata.setdefault("title", path.stem)
            metadata.setdefault("source", str(path))
            if category:
                metadata.setdefault("category", category)

            yield {
                "title": metadata["title"],
                "content": text,
                "metadata": metadata,
            }
