from app.ingest.ingest_runner import IngestRunner


def seed_documents(source_dir: str = "sample_docs") -> None:
    runner = IngestRunner(source_dir=source_dir)
    runner.run(create_schema=True)


if __name__ == "__main__":
    seed_documents()
