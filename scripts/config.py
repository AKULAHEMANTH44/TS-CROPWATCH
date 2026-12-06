# scripts/config.py
"""Configuration validation utilities for TS‑CropWatch.

The module provides a single public function :func:`check_env` that verifies the
presence of the environment variables required for a live integration run.
It does **not** attempt to connect to any external service – the function only
inspects ``os.getenv`` and returns a structured report that callers (including
tests) can assert against.

The required variables are:

* ``DATABASE_URL`` – full SQLAlchemy‑style DSN. If omitted the individual DB
  components (``DB_HOST``, ``DB_PORT``, ``DB_NAME``, ``DB_USER``, ``DB_PASSWORD``)
  are checked instead.
* ``EE_PROJECT``, ``EE_SERVICE_ACCOUNT`` and ``EE_PRIVATE_KEY_FILE`` – all three
  must be present for Earth Engine calls to be enabled.
* ``EE_OBSERVATION_DAYS`` – optional, defaults to ``30`` when missing.
* ``EE_TIMEOUT_SECONDS`` – optional, defaults to ``25`` seconds when missing.

The function returns a dictionary with two keys:

* ``status`` – ``"ready"`` if *all* required variables are present, otherwise
  ``"missing"``.
* ``missing`` – list of missing variable names (empty when ``status`` is
  ``"ready"``).

Tests can import ``check_env`` and verify its behaviour under different
environment configurations using ``unittest.mock.patch.dict``.
"""

import os
from typing import Dict, List

_REQUIRED_DB_VARS = [
    "DATABASE_URL",
    "DB_HOST",
    "DB_PORT",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
]
_REQUIRED_EE_VARS = ["EE_PROJECT", "EE_SERVICE_ACCOUNT", "EE_PRIVATE_KEY_FILE"]


def _missing_vars(var_names: List[str]) -> List[str]:
    """Return a list of variables from *var_names* that are not set or empty."""
    return [v for v in var_names if not os.getenv(v)]


def check_env() -> Dict[str, object]:
    """Validate required environment variables for a live run.

    Returns
    -------
    dict
        ``{"status": "ready"|"missing", "missing": [<var names>]}``
    """
    missing: List[str] = []

    # Database configuration – either a full DSN or the individual components.
    if not os.getenv("DATABASE_URL"):
        missing.extend(_missing_vars(["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]))

    # Earth Engine configuration – all three are mandatory for EE work.
    missing.extend(_missing_vars(_required_ee_vars()))

    # Optional EE parameters have sensible defaults; they are not required.
    # (No action needed – just ensure they are present if used elsewhere.)

    status = "ready" if not missing else "missing"
    return {"status": status, "missing": missing}


def _required_ee_vars() -> List[str]:
    # Helper to keep the constant list decoupled for easier testing/mocking.
    return _REQUIRED_EE_VARS


# The module can be executed directly for a quick sanity check.
if __name__ == "__main__":
    result = check_env()
    print("Environment check:", result)
