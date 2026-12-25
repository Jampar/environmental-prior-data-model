"""
Copyright (c) 2026, James Parkes
All rights reserved.
Licensed under the BSD 3-Clause License.
See LICENSE.md for full license information.
"""

from pathlib           import Path

from mepc.include.console import Console


def main():
    root         = Path(__file__).resolve().parent.parent
    env_file     = root / ".env"
    example_file = root / ".env.example"

    if not env_file.exists():
        Console.quit(f"Environment file not found: {env_file}")

    Console.info("Generating environment example")

    variables = []
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        if "=" in line:
            key = line.split("=", 1)[0].strip()
            variables.append(f"{key}=")

    example_file.write_text("\n".join(variables) + "\n", encoding="utf-8")

    Console.info(f"Updated {example_file}")


if __name__ == "__main__":
    main()