import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.git.repository_manager import get_repository_metadata

result = get_repository_metadata(
    r"C:\adi files\project and certificates\sat"
)

print(result)

from app.services.repository_service import (
    explore_repository
)

result = explore_repository(
    r"C:\adi files\project and certificates\sat"
)

print(result)