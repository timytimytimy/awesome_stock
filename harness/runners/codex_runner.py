from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from harness.output_parser import parse_structured_output


class CodexRunner:
    """Thin local Codex CLI runner.

    This runner is intentionally conservative: it writes prompts and raw outputs to disk.
    If the local `codex` executable is unavailable, use the manual runner.
    """

    def __init__(self, timeout_seconds: int = 600):
        self.timeout_seconds = timeout_seconds

    def run(self, prompt_path: Path) -> Path:
        codex = shutil.which("codex")
        if not codex:
            raise RuntimeError("codex executable not found; use --runner manual")
        out = prompt_path.with_suffix(".codex-output.yaml")
        raw = prompt_path.with_suffix(".codex-raw-output.txt")
        last = prompt_path.with_suffix(".codex-last-message.txt")
        prompt_text = prompt_path.read_text()
        cmd = [
            codex,
            "exec",
            "--skip-git-repo-check",
            "--output-last-message",
            str(last),
            "-",
        ]
        try:
            proc = subprocess.run(
                cmd,
                input=prompt_text,
                text=True,
                capture_output=True,
                check=False,
                timeout=self.timeout_seconds,
            )
            stdout = proc.stdout
            stderr = proc.stderr
            returncode = proc.returncode
        except subprocess.TimeoutExpired as exc:
            stdout = self._to_text(exc.stdout)
            stderr = self._to_text(exc.stderr) + f"\n# TIMEOUT\nCodex exceeded {self.timeout_seconds} seconds."
            returncode = 124
        raw.write_text(stdout + ("\n# STDERR\n" + stderr if stderr else ""))

        candidates = []
        if last.exists():
            candidates.append(("last message", last.read_text()))
        candidates.append(("stdout", stdout))
        candidates.append(("combined stdout/stderr", raw.read_text()))

        parse_errors: list[str] = []
        for label, text in candidates:
            try:
                out.write_text(self._clean_stdout(text))
                # Prove the persisted file is parseable, not merely written.
                parse_structured_output(out.read_text())
                if returncode != 0:
                    raw.write_text(raw.read_text() + f"\n# NOTE\nCodex exited with {returncode}, but parseable {label} was recovered.\n")
                return out
            except Exception as exc:  # noqa: BLE001 - collect all parse failures for auditability.
                parse_errors.append(f"{label}: {exc}")

        out.write_text(stdout)
        if returncode != 0:
            raise RuntimeError(f"codex exited with {returncode}; raw output saved to {raw}; parse attempts failed: {' | '.join(parse_errors)}")
        raise RuntimeError(f"codex output was not parseable; raw output saved to {raw}; parse attempts failed: {' | '.join(parse_errors)}")
        return out

    def _to_text(self, value: str | bytes | None) -> str:
        if value is None:
            return ""
        if isinstance(value, bytes):
            return value.decode("utf-8", errors="replace")
        return value

    def _clean_stdout(self, stdout: str) -> str:
        """Persist only the parseable runtime envelope when possible."""
        try:
            parsed = parse_structured_output(stdout)
            import yaml

            return yaml.safe_dump(parsed, allow_unicode=True, sort_keys=False)
        except Exception:  # noqa: BLE001 - leave raw stdout for parser fallback.
            return stdout
