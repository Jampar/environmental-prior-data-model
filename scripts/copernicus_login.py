"""
Copyright (c) 2026, James Parkes
All rights reserved.
Licensed under the BSD 3-Clause License.
See LICENSE.md for full license information.
"""

import os
import copernicusmarine

from dotenv          import load_dotenv

from mepc.include.console import Console


def main():

    load_dotenv(override = True)

    username = os.getenv("COPERNICUSMARINE_SERVICE_USERNAME")
    password = os.getenv("COPERNICUSMARINE_SERVICE_PASSWORD")

    if not username or not password:
        Console.quit("Copernicus credentials are missing from .env")

    Console.info("Authenticating with Copernicus Marine...")

    try:
        success = copernicusmarine.login(username        = username,
                                         password        = password,
                                         force_overwrite = True)

        if success is False:
            Console.quit("Copernicus Marine authentication failed")

        Console.info("Copernicus Marine authentication complete")

    except Exception:
        Console.exception("Copernicus Marine authentication failed")
        raise SystemExit(1)


if __name__ == "__main__":
    main()