import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database.connection import SessionLocal, init_db
from app.database.models import Repository
from app.git.repository_manager import get_repository_metadata

repository_path = r"C:\adi files\project and certificates\sat"
metadata = get_repository_metadata(
    repository_path
)

print(metadata)

from app.services.repository_service import (
    analyse_repository,
    explore_repository,
    register_repository
)

result = explore_repository(
    repository_path
)

print(result)

from app.parser.python_parser import (
    analyse_python_file
)

result = analyse_python_file("sample.py")

print(result.model_dump())

print("\n\n")
init_db()

with SessionLocal() as db:
    repository = (
        db.query(Repository)
        .filter(Repository.path == metadata["path"])
        .first()
    )
    if repository is None:
        repository = register_repository(
            db,
            name=Path(repository_path).name,
            path=repository_path
        )

    result = analyse_repository(db, repository)
    analysis = result["analysis"]
    print({
        "analysis_id": analysis.id,
        "repository_id": analysis.repository_id,
        "total_files": analysis.total_files,
        "total_python_files": analysis.total_python_files,
        "total_directories": analysis.total_directories,
        "total_classes": analysis.total_classes,
        "total_functions": analysis.total_functions
    })