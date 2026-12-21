"""Run backend checks or serve the real API for the browser tests."""

import argparse
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", type=int, metavar="PORT")
    args = parser.parse_args()

    with TemporaryDirectory(prefix="ecoquiz-tests-") as directory, patch(
        "dotenv.load_dotenv", return_value=False
    ):
        os.environ.update(
            ECOQUIZ_DB_PATH=str(Path(directory) / "ecoquiz.db"),
            AI_PROVIDER="mock",
            GROQ_API_KEY="",
            JWT_SECRET="ecoquizai-offline-test-secret-only-2026",
            JWT_ALGORITHM="HS256",
            ACCESS_TOKEN_EXPIRE_MINUTES="60",
        )

        if args.serve is not None:
            import uvicorn

            uvicorn.run("main:app", host="127.0.0.1", port=args.serve)
            return 0

        suite = unittest.defaultTestLoader.discover("tests")
        return int(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())


if __name__ == "__main__":
    raise SystemExit(main())
