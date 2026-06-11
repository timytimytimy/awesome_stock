from __future__ import annotations

import hashlib
import shutil
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


class SourceSnapshotter:
    """Create reproducible local snapshots for evidence sources.

    The first version is intentionally conservative: local file sources are copied;
    remote sources are fetched only when explicitly enabled. Otherwise the harness
    stores a metadata placeholder so every evidence row still has a stable local
    audit target.
    """

    def __init__(self, snapshot_dir: Path, fetch_remote: bool = False, timeout_seconds: int = 10, max_bytes: int = 2_000_000, hash_algorithm: str = "sha256", allowed_domains: list[str] | None = None, blocked_domains: list[str] | None = None, redact_query_params: list[str] | None = None):
        self.snapshot_dir = snapshot_dir
        self.fetch_remote = fetch_remote
        self.timeout_seconds = timeout_seconds
        self.max_bytes = max_bytes
        self.hash_algorithm = hash_algorithm
        self.allowed_domains = set(allowed_domains or [])
        self.blocked_domains = set(blocked_domains or [])
        self.redact_query_params = set(redact_query_params or ["token", "access_token", "api_key", "key", "secret", "password", "signature", "sig"])
        self.snapshot_dir.mkdir(parents=True, exist_ok=True)

    def snapshot(self, evidence_id: str, title: str, url_or_path: str, artifact_path: Path) -> str:
        safe_id = self._safe_name(evidence_id)
        if url_or_path.startswith("file://"):
            src = Path(url_or_path.removeprefix("file://"))
            if src.exists() and src.is_file():
                dst = self.snapshot_dir / f"{safe_id}{src.suffix or '.snapshot'}"
                shutil.copyfile(src, dst)
                digest = self._hash_bytes(dst.read_bytes())
                self._write_metadata(safe_id + "-metadata", title, url_or_path, artifact_path, "file_copied", snapshot_path=str(dst), content_hash=digest)
                return str(dst)
            return self._write_metadata(safe_id, title, url_or_path, artifact_path, "file_missing")

        if url_or_path.startswith(("http://", "https://")) and self.fetch_remote:
            return self._fetch_remote(safe_id, title, self._canonicalize_url(url_or_path), artifact_path)

        status = "metadata_only" if url_or_path else "no_url_or_path"
        return self._write_metadata(safe_id, title, self._canonicalize_url(url_or_path) if url_or_path else url_or_path, artifact_path, status)

    def _fetch_remote(self, safe_id: str, title: str, url: str, artifact_path: Path) -> str:
        try:
            domain_error = self._domain_error(url)
            if domain_error:
                return self._write_metadata(safe_id, title, url, artifact_path, domain_error)
            req = urllib.request.Request(url, headers={"User-Agent": "serenity-harness-source-snapshotter/1.0"})
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:  # noqa: S310 - user-controlled research URLs are expected here.
                content_type = resp.headers.get("content-type", "")
                status_code = getattr(resp, "status", "")
                body = resp.read(self.max_bytes)
            suffix = ".html" if "html" in content_type else ".snapshot"
            dst = self.snapshot_dir / f"{safe_id}{suffix}"
            digest = self._hash_bytes(body)
            header = (
                f"title: {title}\n"
                f"url_or_path: {url}\n"
                f"artifact_path: {artifact_path}\n"
                f"retrieved_at: {self._now()}\n"
                f"http_status: {status_code}\n"
                f"content_type: {content_type}\n"
                f"hash_algorithm: {self.hash_algorithm}\n"
                f"content_hash: {digest}\n"
                f"accessed_snapshot: fetched_remote\n\n"
            )
            dst.write_bytes(header.encode("utf-8") + body)
            self._write_metadata(safe_id + "-metadata", title, url, artifact_path, "fetched_remote", snapshot_path=str(dst), content_hash=digest, http_status=str(status_code), content_type=content_type)
            return str(dst)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            return self._write_metadata(safe_id, title, url, artifact_path, f"fetch_failed: {exc}")

    def _write_metadata(self, safe_id: str, title: str, url_or_path: str, artifact_path: Path, status: str, snapshot_path: str = "", content_hash: str = "", http_status: str = "", content_type: str = "") -> str:
        raw = self.snapshot_dir / f"{safe_id}.source.txt"
        raw.write_text(
            f"title: {title}\n"
            f"url_or_path: {url_or_path}\n"
            f"artifact_path: {artifact_path}\n"
            f"retrieved_at: {self._now()}\n"
            f"http_status: {http_status}\n"
            f"content_type: {content_type}\n"
            f"hash_algorithm: {self.hash_algorithm}\n"
            f"content_hash: {content_hash}\n"
            f"snapshot_path: {snapshot_path}\n"
            f"accessed_snapshot: {status}\n"
        )
        return str(raw)

    def _safe_name(self, text: str) -> str:
        return "".join(ch if ch.isalnum() or ch in "._-" else "-" for ch in text)[:160] or "source"

    def _canonicalize_url(self, url: str) -> str:
        if not url.startswith(("http://", "https://")):
            return url
        parsed = urllib.parse.urlsplit(url)
        query = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
        redacted = []
        for key, value in query:
            if key.lower() in self.redact_query_params:
                redacted.append((key, "REDACTED"))
            else:
                redacted.append((key, value))
        return urllib.parse.urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), parsed.path, urllib.parse.urlencode(redacted), ""))

    def _domain_error(self, url: str) -> str:
        host = urllib.parse.urlsplit(url).hostname or ""
        if host in self.blocked_domains:
            return f"blocked_domain: {host}"
        if self.allowed_domains and host not in self.allowed_domains:
            return f"not_in_allowed_domains: {host}"
        return ""

    def _hash_bytes(self, body: bytes) -> str:
        try:
            h = hashlib.new(self.hash_algorithm)
        except ValueError:
            h = hashlib.sha256()
        h.update(body)
        return h.hexdigest()

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()
