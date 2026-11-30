"""Small, dependency-free loader for local environment configuration."""

import os
from pathlib import Path


def load_local_env():
    """Load variables from the untracked .env file without overwriting the shell."""
    candidates = [
        Path(__file__).parent.parent / ".env",
        Path(__file__).with_name(".env"),
    ]
    env_file = next((f for f in candidates if f.exists()), None)
    if not env_file:
        return

    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


load_local_env()
