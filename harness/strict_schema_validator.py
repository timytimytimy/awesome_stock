from __future__ import annotations

from pathlib import Path
from typing import Any

from .io_utils import read_yaml
from .models import ValidationResult


class StrictSchemaValidator:
    """Small JSON-Schema-like validator for harness runtime objects.

    It supports the subset the harness needs locally: type, required,
    properties, enum, const, anyOf, $ref, $defs, items, minItems, and additionalProperties=false.
    Domain-specific cross-field checks remain in the Python validators.
    """

    def __init__(self, schema_dir: Path):
        self.schema_dir = schema_dir

    def validate_named(self, name: str, data: Any) -> ValidationResult:
        schema_path = self.schema_dir / f"{name}.schema.json"
        if not schema_path.exists():
            schema_path = self.schema_dir / f"{name}.schema.yaml"
        schema = read_yaml(schema_path)
        if not schema:
            return ValidationResult.accepted()
        errors: list[str] = []
        self._validate(schema, data, "$", errors, schema)
        if errors:
            return ValidationResult.repair(errors)
        return ValidationResult.accepted()

    def validate_artifact(self, artifact: dict[str, Any]) -> ValidationResult:
        base = self.validate_named("artifact", artifact)
        if not base.ok:
            return base
        artifact_type = artifact.get("artifact_type")
        if isinstance(artifact_type, str):
            typed = self.validate_named(f"artifact.{artifact_type}", artifact.get("content") if isinstance(artifact.get("content"), dict) else artifact)
            if not typed.ok:
                return typed
        return ValidationResult.accepted()

    def _validate(self, schema: dict[str, Any], data: Any, path: str, errors: list[str], root_schema: dict[str, Any] | None = None) -> None:
        root_schema = root_schema or schema
        if "$ref" in schema:
            ref = schema["$ref"]
            if isinstance(ref, str) and ref.startswith("#/$defs/"):
                name = ref.removeprefix("#/$defs/")
                target = (root_schema.get("$defs") or {}).get(name)
                if isinstance(target, dict):
                    self._validate(target, data, path, errors, root_schema)
                    return
            errors.append(f"{path} has unsupported $ref: {ref}")
            return
        if "anyOf" in schema:
            branch_errors: list[list[str]] = []
            for branch in schema["anyOf"]:
                local: list[str] = []
                self._validate(branch, data, path, local, root_schema)
                if not local:
                    return
                branch_errors.append(local)
            errors.append(f"{path} does not match anyOf: " + " | ".join("; ".join(x) for x in branch_errors[:3]))
            return

        expected = schema.get("type")
        if expected and not self._type_ok(expected, data):
            errors.append(f"{path} expected {expected}, got {type(data).__name__}")
            return

        if "enum" in schema and data not in schema["enum"]:
            errors.append(f"{path} expected one of {schema['enum']}, got {data!r}")

        if "const" in schema and data != schema["const"]:
            errors.append(f"{path} expected const {schema['const']!r}, got {data!r}")

        if isinstance(data, dict):
            for key in schema.get("required", []):
                if key not in data:
                    errors.append(f"{path} missing required key: {key}")
            properties = schema.get("properties", {})
            for key, subschema in properties.items():
                if key in data:
                    self._validate(subschema, data[key], f"{path}.{key}", errors, root_schema)
            if schema.get("additionalProperties") is False:
                extra = sorted(set(data) - set(properties))
                if extra:
                    errors.append(f"{path} has unexpected keys: {', '.join(extra)}")

        if isinstance(data, list) and "items" in schema:
            for idx, item in enumerate(data):
                self._validate(schema["items"], item, f"{path}[{idx}]", errors, root_schema)
            min_items = schema.get("minItems")
            if isinstance(min_items, int) and len(data) < min_items:
                errors.append(f"{path} requires at least {min_items} items")

    def _type_ok(self, expected: str | list[str], data: Any) -> bool:
        if isinstance(expected, list):
            return any(self._type_ok(one, data) for one in expected)
        checks = {
            "object": lambda x: isinstance(x, dict),
            "array": lambda x: isinstance(x, list),
            "string": lambda x: isinstance(x, str),
            "boolean": lambda x: isinstance(x, bool),
            "number": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool),
            "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
            "null": lambda x: x is None,
        }
        return checks.get(expected, lambda _x: True)(data)
