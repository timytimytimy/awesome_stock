from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


TERMINAL_TASK_STATES = {"ACCEPTED", "REJECTED", "SKIPPED_WITH_CAP", "FAILED"}


@dataclass
class ValidationResult:
    ok: bool
    status: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    confidence_cap: str | None = None

    @classmethod
    def accepted(cls, warnings: list[str] | None = None, confidence_cap: str | None = None) -> "ValidationResult":
        return cls(True, "accepted", warnings=warnings or [], confidence_cap=confidence_cap)

    @classmethod
    def rejected(cls, errors: list[str], warnings: list[str] | None = None, confidence_cap: str | None = None) -> "ValidationResult":
        return cls(False, "rejected", errors=errors, warnings=warnings or [], confidence_cap=confidence_cap)

    @classmethod
    def repair(cls, errors: list[str], warnings: list[str] | None = None, confidence_cap: str | None = None) -> "ValidationResult":
        return cls(False, "repair_requested", errors=errors, warnings=warnings or [], confidence_cap=confidence_cap)


@dataclass
class Paths:
    skill_root: Path
    run_dir: Path

    @property
    def db_path(self) -> Path:
        return self.run_dir / "db.sqlite"

    @property
    def artifacts_dir(self) -> Path:
        return self.run_dir / "artifacts"

    @property
    def handoffs_dir(self) -> Path:
        return self.run_dir / "handoffs"

    @property
    def audit_dir(self) -> Path:
        return self.run_dir / "audit"

    @property
    def logs_dir(self) -> Path:
        return self.run_dir / "logs"

    @property
    def prompts_dir(self) -> Path:
        return self.run_dir / "prompts"

    @property
    def reports_dir(self) -> Path:
        return self.run_dir / "reports"

    def ensure(self) -> None:
        for path in [self.run_dir, self.artifacts_dir, self.handoffs_dir, self.audit_dir, self.logs_dir, self.prompts_dir, self.reports_dir]:
            path.mkdir(parents=True, exist_ok=True)
