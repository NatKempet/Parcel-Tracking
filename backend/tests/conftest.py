import os
os.environ["DATABASE_URL"] = "sqlite:///./test_parcels.db"
os.environ["REDIS_URL"] = "redis://localhost:6379/15"

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.session import Base, engine, get_db

@pytest.fixture()
def client(tmp_path):
    test_engine = __import__("sqlalchemy").create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    TestingSession = __import__("sqlalchemy").orm.sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine
    )
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    import app.api.parcels as parcel_api
    parcel_api.cache_get = lambda parcel_id: None
    parcel_api.cache_set = lambda parcel_id, payload: None
    parcel_api.cache_delete = lambda parcel_id: None

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()
