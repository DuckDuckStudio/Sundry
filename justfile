set windows-shell := ["pwsh", "-c"]

build:
    uv sync --group "build"
    uv run pyinstaller --onefile --distpath="Release" --name="sundry" "src/sundry.py" --collect-data "ajaw" -i "icon/Sundry.ico"
    cp -v "src/fun.txt" "Release"
    cp -v "LICENSE" "Release"
    ./Release/sundry --version

lint:
    uv sync --all-groups
    -uv run mypy .
    -uv run pylint src tests "自动化脚本"
    -uv run pyright
    -uv run ruff check
    -uv run ty check
