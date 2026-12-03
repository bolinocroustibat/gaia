"""Single entry point for Gaia Archive ADQL jobs.

Anonymous jobs share one queue of 50 jobs for every anonymous user, which fills up
after a release. Set ``GAIA_USER`` and ``GAIA_PASSWORD`` (an ESA Cosmos account),
in the environment or in the repository's ``.env`` file, to run jobs in your own
queue.
"""

import os
import time
from pathlib import Path
from typing import Any

_DONE = {"COMPLETED", "ERROR", "ABORTED"}
USER_ENV = "GAIA_USER"
PASSWORD_ENV = "GAIA_PASSWORD"
ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
# The archive resets connections under load, as on release day.
LOGIN_ATTEMPTS = 4

_logged_in = False


class ArchiveError(RuntimeError):
    """The Gaia Archive rejected a job or could not be reached."""


def read_env_file(path: Path) -> dict[str, str]:
    """``KEY=value`` lines of a .env file; blank lines and ``#`` comments skipped."""
    if not path.is_file():
        return {}
    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip("'\"")
    return values


def _login(gaia: Any) -> None:
    """Log in once per process when credentials are set in the environment."""
    global _logged_in
    if _logged_in:
        return
    settings = {**read_env_file(ENV_FILE), **os.environ}
    user = settings.get(USER_ENV)
    password = settings.get(PASSWORD_ENV)
    if not user or not password:
        return
    for attempt in range(1, LOGIN_ATTEMPTS + 1):
        try:
            gaia.login(user=user, password=password)
        except Exception as exc:
            if attempt == LOGIN_ATTEMPTS:
                msg = f"Gaia archive login failed for {user}: {exc}"
                raise ArchiveError(msg) from exc
            time.sleep(10 * attempt)
            continue
        _logged_in = True
        return


def run_query(
    query: str,
    *,
    main_table: str | None = None,
    dump_to_file: bool = False,
    output_format: str = "csv",
    output_path: Path | None = None,
) -> Any:
    """Run one async ADQL job and return its table, or a path when dumping to disk."""
    from astroquery.gaia import Gaia

    _login(Gaia)
    if main_table is not None:
        Gaia.MAIN_GAIA_TABLE = main_table
    previous_limit = Gaia.ROW_LIMIT
    Gaia.ROW_LIMIT = -1
    try:
        kwargs: dict[str, Any] = {"background": True}
        if dump_to_file:
            kwargs["dump_to_file"] = True
            kwargs["output_format"] = output_format
        try:
            job = Gaia.launch_job_async(query, **kwargs)
        except Exception as exc:
            msg = f"Gaia archive request failed: {exc}"
            raise ArchiveError(msg) from exc
        phase = _wait(job)
        if phase != "COMPLETED":
            detail = job.get_error()
            msg = f"Gaia job {job.jobid} {phase}: {detail}"
            raise ArchiveError(msg)
        if not dump_to_file:
            try:
                return job.get_results()
            except Exception as exc:
                msg = f"Gaia archive request failed: {exc}"
                raise ArchiveError(msg) from exc
        result_file = job.outputFile
        if not result_file:
            msg = f"Gaia job {job.jobid} completed but no outputFile was set"
            raise ArchiveError(msg)
        result_path = Path(result_file)
        if output_path is None:
            return result_path
        output_path.parent.mkdir(parents=True, exist_ok=True)
        result_path.replace(output_path)
        return output_path
    finally:
        Gaia.ROW_LIMIT = previous_limit


def _wait(job: Any) -> str:
    try:
        while True:
            phase = job.get_phase(update=True)
            if phase in _DONE:
                return str(phase)
            time.sleep(15)
    except Exception as exc:
        msg = f"Gaia archive request failed: {exc}"
        raise ArchiveError(msg) from exc
