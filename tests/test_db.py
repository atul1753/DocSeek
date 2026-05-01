from app.db.models import Document


def test_document_model_has_expected_columns():
    assert Document.__tablename__ == "documents"
    expected_columns = {"id", "title", "content", "metadata", "embedding", "created_at"}
    model_columns = set(Document.__table__.columns.keys())
    assert expected_columns <= model_columns
