from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml


class OutputParseError(ValueError):
    pass


FENCE_RE = re.compile(r"```(?:yaml|yml|json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)
RUNTIME_KEYS = ("artifacts", "artifact", "handoff_packets", "handoff_packet")
CODEX_TRAILER_RE = re.compile(
    r"(?m)^(?:\d{4}-\d{2}-\d{2}T.*\bWARN\b|tokens used\b|# STDERR\b|<html\b|<!doctype html\b).*$",
    re.IGNORECASE,
)


def parse_structured_output(text: str) -> dict[str, Any]:
    """Parse agent output into a dict.

    Accepts raw YAML/JSON, or Markdown containing a fenced YAML/JSON block.
    Returns an empty runtime envelope when output is blank. Raises OutputParseError
    with actionable context when no structured block can be parsed.
    """
    stripped = text.strip()
    if not stripped:
        return {"artifacts": [], "handoff_packets": []}

    candidates = _candidate_blocks(stripped)
    candidates.extend(m.group(1).strip() for m in FENCE_RE.finditer(text))
    errors: list[str] = []
    for candidate in candidates:
        if not candidate:
            continue
        try:
            parsed = yaml.safe_load(candidate)
            if isinstance(parsed, dict):
                normalized = _normalize_runtime_envelope(parsed)
                if _has_runtime_content(normalized):
                    return normalized
                errors.append("parsed dict without runtime envelope keys")
            errors.append(f"parsed non-dict object: {type(parsed).__name__}")
        except Exception as exc:  # noqa: BLE001 - collect parse attempts
            errors.append(str(exc))
        try:
            repaired = _quote_plain_scalars(candidate)
            if repaired != candidate:
                parsed = yaml.safe_load(repaired)
                if isinstance(parsed, dict):
                    normalized = _normalize_runtime_envelope(parsed)
                    if _has_runtime_content(normalized):
                        return normalized
                    errors.append("repaired YAML dict without runtime envelope keys")
        except Exception as exc:  # noqa: BLE001
            errors.append("repaired YAML: " + str(exc))
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                normalized = _normalize_runtime_envelope(parsed)
                if _has_runtime_content(normalized):
                    return normalized
                errors.append("json dict without runtime envelope keys")
            errors.append(f"json parsed non-dict object: {type(parsed).__name__}")
        except Exception as exc:  # noqa: BLE001
            errors.append(str(exc))
    raise OutputParseError("could not parse agent output as YAML/JSON dict; attempts: " + " | ".join(errors[:5]))


def _candidate_blocks(text: str) -> list[str]:
    """Return parse candidates, preferring complete runtime envelopes.

    Codex CLI may append warnings, token accounting, or HTML diagnostic pages to
    stdout/stderr. Agents may also append audit logs after the runtime envelope.
    This function keeps the raw text as a fallback but first tries bounded YAML
    blocks starting at the first runtime key and ending before common non-runtime
    sections/trailers.
    """
    cleaned = _strip_codex_trailer(text)
    candidates: list[str] = []
    start_positions = [pos for key in ("artifacts:", "handoff_packets:", "artifact:", "handoff_packet:") if (pos := cleaned.find(key)) >= 0]
    if start_positions:
        start = min(start_positions)
        envelope = cleaned[start:]
        for marker in ["\nhandoff_audit_log:", "\nrouting_decision:", "\nfinal_note:", "\n# STDERR", "\ntokens used"]:
            idx = envelope.find(marker)
            if idx >= 0:
                candidates.append(envelope[:idx].strip())
        candidates.append(envelope.strip())
    candidates.append(cleaned.strip())
    candidates.append(text.strip())
    return _dedupe([c for c in candidates if c])


def _quote_plain_scalars(text: str) -> str:
    out = []
    for line in text.splitlines():
        stripped = line.lstrip()
        if not stripped or stripped.startswith("-") or stripped.startswith("#"):
            out.append(line)
            continue
        if ": " not in stripped:
            out.append(line)
            continue
        key, value = stripped.split(": ", 1)
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_-]*$", key):
            out.append(line)
            continue
        if not value or value[0] in "'\"[{|>&*!":
            out.append(line)
            continue
        if ": " in value:
            prefix = line[: len(line) - len(stripped)]
            escaped = value.replace('"', '\\"')
            out.append(f'{prefix}{key}: "{escaped}"')
        else:
            out.append(line)
    return "\n".join(out)


def _strip_codex_trailer(text: str) -> str:
    lines = []
    for line in text.splitlines():
        if CODEX_TRAILER_RE.match(line):
            break
        lines.append(line)
    return "\n".join(lines).strip()


def _normalize_runtime_envelope(parsed: dict[str, Any]) -> dict[str, Any]:
    if _has_runtime_content(parsed):
        parsed.setdefault("artifacts", [])
        parsed.setdefault("handoff_packets", [])
        if "artifact" in parsed and not parsed["artifacts"]:
            parsed["artifacts"] = [parsed["artifact"]]
        if "handoff_packet" in parsed and not parsed["handoff_packets"]:
            parsed["handoff_packets"] = [parsed["handoff_packet"]]
        return parsed
    if _looks_like_handoff(parsed):
        return {"artifacts": [], "handoff_packets": [parsed]}
    if _looks_like_artifact(parsed):
        return {"artifacts": [parsed], "handoff_packets": []}
    return parsed


def _has_runtime_content(parsed: dict[str, Any]) -> bool:
    return any(key in parsed for key in RUNTIME_KEYS)


def _looks_like_handoff(parsed: dict[str, Any]) -> bool:
    required = {"handoff_id", "from_agent", "to_agent", "intent"}
    return required.issubset(parsed)


def _looks_like_artifact(parsed: dict[str, Any]) -> bool:
    return "artifact_id" in parsed and "artifact_type" in parsed


def _dedupe(items: list[str]) -> list[str]:
    seen = set()
    out = []
    for item in items:
        if item not in seen:
            out.append(item)
            seen.add(item)
    return out


def parse_output_file(path: Path) -> dict[str, Any]:
    return parse_structured_output(path.read_text())
