
from app.services.repository_service import (
    explore_repository
)


def test_explore_repository(tmp_path):

    # Create sample directories
    app_dir = tmp_path / "app"
    app_dir.mkdir()

    # Create Python files
    (app_dir / "main.py").write_text(
        "print('hello')",
        encoding="utf-8"
    )

    # Create another file
    (tmp_path / "README.md").write_text(
        "# My Project",
        encoding="utf-8"
    )

    result = explore_repository(
        str(tmp_path)
    )

    assert result["total_files"] == 2

    assert result["total_directories"] == 1

    assert result["total_python_files"] == 1

    assert "app/main.py" in result["python_files"]


from git import Repo

from app.git.repository_manager import (
    get_repository_metadata
)


def test_git_repository_metadata(tmp_path):

    # Initialise a temporary Git repository
    repo = Repo.init(tmp_path)

    # Configure Git identity for the test
    with repo.config_writer() as config:

        config.set_value(
            "user",
            "name",
            "Test User"
        )

        config.set_value(
            "user",
            "email",
            "test@example.com"
        )

    # Create a file
    file = tmp_path / "main.py"

    file.write_text(
        "print('hello')",
        encoding="utf-8"
    )

    # Commit file
    repo.index.add(["main.py"])

    repo.index.commit("Initial commit")

    result = get_repository_metadata(
        str(tmp_path)
    )

    assert result["latest_commit"] is not None

    assert result["current_branch"] is not None