"""Install the project, prepare its demo database, create an admin, and run locally."""
from __future__ import annotations

import sqlite3
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
VENV = ROOT / ".venv"
PYTHON = VENV / "Scripts" / "python.exe" if sys.platform == "win32" else VENV / "bin" / "python"


def run(*args: str) -> None:
    subprocess.run(args, cwd=ROOT, check=True)


def database_path() -> Path:
    setting = "instance/platform.sqlite3"
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("DATABASE="):
                setting = line.partition("=")[2].strip().strip("\"'") or setting
                break
    path = Path(setting)
    return path if path.is_absolute() else ROOT / path


def main() -> None:
    if sys.version_info < (3, 13):
        raise SystemExit("Для быстрого запуска установите Python 3.13 и повторите команду py -3.13 scripts\\quickstart.py")

    if not PYTHON.exists():
        run(sys.executable, "-m", "venv", str(VENV))
    run(str(PYTHON), "-m", "pip", "install", "-r", "requirements-dev.txt")
    run(str(PYTHON), "scripts/prepare_local.py")
    run(str(PYTHON), "-m", "flask", "--app", "app", "init-db")

    with sqlite3.connect(database_path()) as connection:
        has_admin = connection.execute("SELECT 1 FROM users WHERE role='admin' LIMIT 1").fetchone()
    if not has_admin:
        print("\nСоздайте локальную учётную запись администратора. Пароль вводится скрыто; минимум 10 символов.")
        run(str(PYTHON), "-m", "flask", "--app", "app", "create-admin")

    print("\nСайт запущен локально: http://127.0.0.1:5000 (остановка: Ctrl+C)")
    run(str(PYTHON), "-m", "waitress", "--host=127.0.0.1", "--port=5000", "app:app")


if __name__ == "__main__":
    main()
