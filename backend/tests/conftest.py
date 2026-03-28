"""Pytest fixtures for backend tests."""

from fastapi.testclient import TestClient
import pytest

from main import app
from services import get_repository


@pytest.fixture(autouse=True)
def reset_repository():
    get_repository().reset()
    yield
    get_repository().reset()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
