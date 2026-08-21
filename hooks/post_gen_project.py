#!/usr/bin/env python3
"""Post-generation hook: format Python sources for day-one-green make check."""

import shutil
import subprocess

CLIENT_NAME = "{{ cookiecutter.client_name }}"


def format_python() -> None:
    black = shutil.which("black")
    if not black:
        print("Note: black not on PATH — run `make format` before `make check`.")
        return
    subprocess.run([black, "--line-length", "100", "src", "tests"], check=False)


format_python()

print(
    f"""
{CLIENT_NAME} scaffold generated successfully.

Next steps:
  cd {CLIENT_NAME}
  cp .env.example .env
  make setup
  make check && make test
  make run

Mount edge-inference-engine-rules at .cursor/rules — see foundation README.
"""
)
