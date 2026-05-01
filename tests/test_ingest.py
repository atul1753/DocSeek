from pathlib import Path

from app.ingest.chunker import TextChunker
from app.ingest.loader import DocumentLoader
from app.ingest.parser import DocumentParser


def test_document_parser_extracts_front_matter(tmp_path: Path):
    content = """---\ntitle: Example Document\ncategory: sample\nurl: https://example.com\n---\nThis is test content."""
    file_path = tmp_path / "document.md"
    file_path.write_text(content, encoding="utf-8")

    parser = DocumentParser()
    text, metadata = parser.parse(file_path)

    assert "This is test content." in text
    assert metadata["title"] == "Example Document"
    assert metadata["category"] == "sample"
    assert metadata["url"] == "https://example.com"


def test_text_chunker_creates_overlapped_chunks():
    text = " ".join(f"word{i}" for i in range(1, 1201))
    chunker = TextChunker()

    chunks = chunker.chunk(text, min_words=300, max_words=500, overlap=50)

    assert chunks
    assert all(300 <= len(chunk.split()) <= 500 for chunk in chunks)
    assert chunks[0].split()[:3] == ["word1", "word2", "word3"]
    assert "word501" in chunks[0]


def test_document_loader_discovers_supported_files(tmp_path: Path):
    docs_dir = tmp_path / "sample_docs"
    docs_dir.mkdir()
    (docs_dir / "example.txt").write_text("hello world", encoding="utf-8")
    (docs_dir / "example.md").write_text("# Title\ncontent", encoding="utf-8")
    (docs_dir / "nested").mkdir()
    (docs_dir / "nested" / "example.pdf").write_bytes(b"%PDF-1.4\n%EOF")

    loader = DocumentLoader(str(docs_dir))
    discovered = list(loader.discover_files())

    assert len(discovered) == 3
    assert any(path.suffix == ".txt" for path in discovered)
    assert any(path.suffix == ".md" for path in discovered)
    assert any(path.suffix == ".pdf" for path in discovered)
