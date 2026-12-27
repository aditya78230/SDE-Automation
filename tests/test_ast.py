
from app.parser.python_parser import (
    analyse_python_file
)


def test_extract_function(tmp_path):

    file = tmp_path / "sample.py"

    file.write_text(
        "def calculate(a, b):\n"
        "    return a + b\n",
        encoding="utf-8"
    )

    result = analyse_python_file(
        str(file)
    )

    assert len(result.functions) == 1

    assert (
        result.functions[0].name
        == "calculate"
    )

    assert (
        result.functions[0].arguments
        == ["a", "b"]
    )


def test_extract_class(tmp_path):

    file = tmp_path / "sample.py"

    file.write_text(
        "class User:\n"
        "    def get_user(self):\n"
        "        pass\n",
        encoding="utf-8"
    )

    result = analyse_python_file(
        str(file)
    )

    assert len(result.classes) == 1

    assert result.classes[0].name == "User"

    assert (
        result.classes[0].methods
        == ["get_user"]
    )


def test_extract_imports(tmp_path):

    file = tmp_path / "sample.py"

    file.write_text(
        "import os\n"
        "from pathlib import Path\n",
        encoding="utf-8"
    )

    result = analyse_python_file(
        str(file)
    )

    assert "os" in result.imports

    assert "pathlib.Path" in result.imports


def test_invalid_python_file(tmp_path):

    file = tmp_path / "broken.py"

    file.write_text(
        "def broken(\n"
        "    print('hello')\n",
        encoding="utf-8"
    )

    result = analyse_python_file(
        str(file)
    )

    assert result.analysis_error is not None

    assert result.functions == []
