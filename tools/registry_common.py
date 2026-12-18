from __future__ import annotations

from datetime import UTC, datetime
import json
import os
import re
import secrets
import stat
from pathlib import Path
from typing import Any

ALPHABET = "ABCDEFGHJKLMNPQRSTVWXYZ"
# Holder policy from PR 8. All four names are ordinary Base23 strings.
# A future assignment needs an explicit change to the corresponding hold.
RESERVATION_ONLY_DOMAINS = frozenset({"L", "LS", "LSM", "LSMC"})
# The public index schema version is independent of the registry Git tag.
REGISTRY_VERSION = "0.1.1"
STABLE_GENERATED_AT = "1970-01-01T00:00:00Z"

ROOT = Path(__file__).resolve().parents[1]
DOMAIN_DIR = ROOT / "registry" / "domains"
GENERATED_INDEX = ROOT / "registry" / "generated" / "domains.json"
SCHEMA_PATH = ROOT / "schemas" / "domain.schema.json"

_LOWERCASE_RE = re.compile(r"[a-z]")
_ISSUER_RE = re.compile(r"^[a-z0-9]+(?:[._-][a-z0-9]+)*$")
REGISTRY_STATUSES = frozenset({"reserved", "assigned", "retired", "disputed"})
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d .()/-]{7,}\d)(?!\w)")
_POSTAL_RE = re.compile(
    r"\b\d{1,6}\s+[A-Za-z0-9 .'-]+\s+"
    r"(?:Street|St\.?|Avenue|Ave\.?|Road|Rd\.?|Boulevard|Blvd\.?|"
    r"Lane|Ln\.?|Drive|Dr\.?|Court|Ct\.?)\b",
    re.IGNORECASE,
)
_ISO_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def canonical_json(data: Any) -> str:
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def _unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    record: dict[str, Any] = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"duplicate JSON field {key!r}")
        record[key] = value
    return record


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
    except ValueError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc


def _directory_open_flags() -> int:
    try:
        return os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    except AttributeError as exc:
        raise OSError("secure generated output writes are unsupported") from exc


def _open_descendant_directory(root: Path, parts: tuple[str, ...]) -> int:
    directory_fd = os.open(root, _directory_open_flags())
    try:
        for part in parts:
            child_fd = os.open(part, _directory_open_flags(), dir_fd=directory_fd)
            os.close(directory_fd)
            directory_fd = child_fd
        return directory_fd
    except Exception:
        os.close(directory_fd)
        raise


def _create_temporary_file(directory_fd: int, destination: str) -> tuple[int, str]:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    for _ in range(100):
        temporary = f".{destination}.{secrets.token_hex(16)}.tmp"
        try:
            file_fd = os.open(temporary, flags, 0o666, dir_fd=directory_fd)
        except FileExistsError:
            continue
        if not stat.S_ISREG(os.fstat(file_fd).st_mode):
            os.close(file_fd)
            os.unlink(temporary, dir_fd=directory_fd)
            raise OSError("generated output temporary file is not regular")
        return file_fd, temporary
    raise FileExistsError("could not create a unique generated output temporary file")


def write_json(root: Path, relative_path: Path, data: Any) -> None:
    """Atomically write JSON below root without following supplied links."""
    if relative_path.is_absolute() or ".." in relative_path.parts:
        raise ValueError("generated output path must be a descendant of the registry root")
    parts = relative_path.parts
    if not parts or parts[-1] in {"", ".", ".."}:
        raise ValueError("generated output path must name a file")

    directory_fd = _open_descendant_directory(root, parts[:-1])
    temporary: str | None = None
    temporary_fd = -1
    try:
        destination = parts[-1]
        try:
            destination_stat = os.stat(
                destination, dir_fd=directory_fd, follow_symlinks=False
            )
        except FileNotFoundError:
            destination_stat = None
        if destination_stat is not None and not stat.S_ISREG(destination_stat.st_mode):
            raise ValueError(f"refusing to replace non-regular output: {root / relative_path}")

        temporary_fd, temporary = _create_temporary_file(directory_fd, destination)
        if destination_stat is not None:
            os.fchmod(temporary_fd, stat.S_IMODE(destination_stat.st_mode))
        temporary_file = os.fdopen(temporary_fd, "w", encoding="utf-8")
        temporary_fd = -1
        with temporary_file:
            temporary_file.write(canonical_json(data))
            temporary_file.flush()
            os.fsync(temporary_file.fileno())
        os.replace(
            temporary,
            destination,
            src_dir_fd=directory_fd,
            dst_dir_fd=directory_fd,
        )
        temporary = None
    finally:
        if temporary_fd >= 0:
            os.close(temporary_fd)
        if temporary is not None:
            try:
                os.unlink(temporary, dir_fd=directory_fd)
            except FileNotFoundError:
                pass
        os.close(directory_fd)


def domain_paths(root: Path = ROOT) -> list[Path]:
    domain_dir = root / "registry" / "domains"
    if not domain_dir.is_dir():
        raise ValueError(f"missing domain directory: {domain_dir}")
    return sorted(domain_dir.glob("*.json"), key=lambda path: path.name)


def validate_domain_code(code: Any, *, status: str | None = None) -> str | None:
    """Availability lookups omit status. Registry records supply their own status."""
    error = validate_issuance_code(code)
    if error:
        return error
    if status not in (None, "reserved") and code in RESERVATION_ONLY_DOMAINS:
        return f"{code} is available for reservation only"
    return None


def validate_issuance_code(code: Any) -> str | None:
    """Validate the shared Meridian 2.0.0 SITE and APP spelling, without normalization."""
    if not isinstance(code, str):
        return "code must be a string"
    if not 1 <= len(code) <= 4:
        return "code must be 1-4 letters"
    if not code.isascii():
        return "code must be ASCII"
    if _LOWERCASE_RE.search(code):
        return "lowercase is not permitted in a Meridian code"
    invalid = sorted(set(code).difference(ALPHABET))
    if invalid:
        return (
            f"forbidden Meridian character(s) {invalid!r}. "
            f"Use only the Base23 letters {ALPHABET}"
        )
    return None


def walk_strings(value: Any, path: str = "$") -> list[tuple[str, str]]:
    if isinstance(value, str):
        return [(path, value)]
    if isinstance(value, list):
        found: list[tuple[str, str]] = []
        for index, item in enumerate(value):
            found.extend(walk_strings(item, f"{path}[{index}]"))
        return found
    if isinstance(value, dict):
        found = []
        for key, item in value.items():
            found.extend(walk_strings(item, f"{path}.{key}"))
        return found
    return []


def string_content_errors(record: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for path, text in walk_strings(record):
        if text != text.strip():
            errors.append(f"{path}: string must not have leading or trailing whitespace")
    return errors


def pii_errors(record: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for path, text in walk_strings(record):
        if _EMAIL_RE.search(text):
            errors.append(f"{path}: raw email address is not allowed in public JSON")
        for match in _PHONE_RE.finditer(text):
            candidate = match.group(0)
            if not _ISO_DATE_RE.fullmatch(candidate):
                errors.append(f"{path}: raw phone number is not allowed in public JSON")
                break
        if _POSTAL_RE.search(text):
            errors.append(f"{path}: raw postal address is not allowed in public JSON")
    return errors


def build_index_payload(records: list[dict[str, Any]], *, stable: bool) -> dict[str, Any]:
    sorted_records = sorted(records, key=lambda record: record["domain"])
    generated_at = (
        STABLE_GENERATED_AT
        if stable
        else datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    )
    return {
        "generated_at": generated_at,
        "registry_version": REGISTRY_VERSION,
        "domain_count": len(sorted_records),
        "domains": sorted_records,
    }


def domain_record_code(record: Any) -> str:
    """Read one unambiguous SITE and state from a source or public index row."""
    if not isinstance(record, dict):
        raise ValueError("domain record must be a JSON object")
    status = record.get("status")
    if not isinstance(status, str) or status not in REGISTRY_STATUSES:
        raise ValueError("missing or invalid domain status")
    domain = record.get("domain")
    error = validate_domain_code(domain, status=status)
    if error:
        raise ValueError(error)
    return domain


def load_records(root: Path = ROOT) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in domain_paths(root):
        data = read_json(path)
        try:
            domain = domain_record_code(data)
        except ValueError as exc:
            raise ValueError(f"{path}: {exc}") from exc
        if path.stem != domain:
            raise ValueError(f"{path}: filename {path.stem!r} must match domain {domain!r}")
        records.append(data)
    return sorted(records, key=lambda record: record["domain"])


def validate_prefix_record(record: Any, domains: dict[str, dict[str, Any]]) -> None:
    """Validate the small prefix-request contract; approval remains a main PR."""
    fields = {"domain", "prefix", "issuer_app_code", "status"}
    if not isinstance(record, dict) or set(record) != fields:
        raise ValueError("prefix record requires exactly: " + ", ".join(sorted(fields)))
    error = validate_domain_code(record["domain"], status=record["status"])
    if error:
        raise ValueError(f"domain: {error}")
    error = validate_issuance_code(record["prefix"])
    if error:
        raise ValueError(f"prefix: {error}")
    domain = domains.get(record["domain"])
    if domain is None or domain.get("prefix_authority") != "domain_holder":
        raise ValueError("prefix requires a registered domain with domain-holder authority")
    owner = record["issuer_app_code"]
    if not isinstance(owner, str) or not _ISSUER_RE.fullmatch(owner):
        raise ValueError("issuer_app_code must be an exact lowercase governance token")
    if not isinstance(record["status"], str) or record["status"] not in REGISTRY_STATUSES:
        raise ValueError("prefix status must be reserved, assigned, retired, or disputed")


def load_prefix_records(root: Path, domains: list[dict[str, Any]]) -> list[dict[str, Any]]:
    prefix_dir = root / "registry" / "prefixes"
    if not prefix_dir.is_dir():
        raise ValueError(f"missing prefix directory: {prefix_dir}")
    by_domain = {record["domain"]: record for record in domains}
    records = []
    for path in sorted(prefix_dir.glob("*/*.json")):
        record = read_json(path)
        validate_prefix_record(record, by_domain)
        if (path.parent.name, path.stem) != (record["domain"], record["prefix"]):
            raise ValueError(f"{path}: path must match the record's domain and prefix")
        records.append(record)
    return records


def build_prefix_ownership_payload(
    records: list[dict[str, Any]], domains: list[dict[str, Any]]
) -> dict[str, Any]:
    """Export only assigned prefixes under issuable domain states for Meridian."""
    domain_states = {record["domain"]: record["status"] for record in domains}
    ownership: dict[str, dict[str, dict[str, str]]] = {}
    for record in records:
        if record["status"] != "assigned":
            continue
        if domain_states[record["domain"]] not in {"assigned", "reserved"}:
            continue
        ownership.setdefault(record["domain"], {})[record["prefix"]] = {
            "issuer_app_code": record["issuer_app_code"]
        }
    return {"version": "1", "ownership": ownership}
