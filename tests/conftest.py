import pytest
import tempfile
from pathlib import Path


@pytest.fixture
def tmp_notes_dir():
    with tempfile.TemporaryDirectory() as d:
        yield Path(d)
