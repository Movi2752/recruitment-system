import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["ADMIN_EMAIL"] = "admin@agency.local"
os.environ["ADMIN_PASSWORD"] = "admin-pass"
import pytest
from app.database import Base, engine


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    from app import main  # noqa: F401  (seed admin after recreate)
    if hasattr(main, "ensure_admin"):
        main.ensure_admin()
    yield
