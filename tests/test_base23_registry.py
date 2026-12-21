"""Exercise the public registry contract without creating or issuing EUIDs."""
from __future__ import annotations

import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_index import build_index  # noqa: E402
from check_domain import main as check_domain  # noqa: E402
from registry_common import (  # noqa: E402
    build_prefix_ownership_payload,
    load_prefix_records,
    load_records,
    validate_domain_code,
    validate_prefix_record,
)
from request_prefix import main as request_prefix  # noqa: E402
from validate_registry import load_schema  # noqa: E402


def _document(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def _site(code: str) -> dict:
    record = json.loads((ROOT / "registry/domains/D.json").read_text())
    record.update(domain=code, status="assigned", prefix_authority="domain_holder")
    return record


def _app(site: str, prefix: str, status: str = "assigned") -> dict:
    return dict(domain=site, prefix=prefix, status=status, issuer_app_code="qeo2")


def _buildable_registry(root: Path) -> None:
    _document(root / "registry/domains/Q.json", _site("Q"))
    (root / "registry/prefixes").mkdir(parents=True)
    (root / "registry/generated").mkdir()


@pytest.fixture(scope="module")
def site_schema():
    return Draft202012Validator(load_schema(ROOT))


@pytest.mark.parametrize("letter", "ABCDEFGHJKLMNPQRSTVWXYZ")
def test_site_and_app_share_the_complete_base23_alphabet(letter, site_schema):
    # Include L inside ordinary four-letter sites, independent of the holds.
    site = f"Q{letter}LL"
    assert site_schema.is_valid(_site(site))
    assert validate_domain_code(site, status="assigned") is None
    validate_prefix_record(_app(site, letter), {site: _site(site)})


@pytest.mark.parametrize(
    "code", [*"IOU0123456789", "", "ABCDE", "L ", " L", "L\n", "l", "Ｌ", "A-"]
)
def test_invalid_tokens_are_rejected_by_schema_and_both_tools(code, site_schema):
    assert not site_schema.is_valid(_site(code))
    assert validate_domain_code(code) is not None
    with pytest.raises(ValueError, match="prefix"):
        validate_prefix_record(_app("Q", code), {"Q": _site("Q")})


@pytest.mark.parametrize("site", ["L", "LS", "LSM", "LSMC"])
def test_exact_holds_prohibit_assignments_at_both_levels(site, site_schema):
    assert not site_schema.is_valid(_site(site))
    assert validate_domain_code(site, status="assigned")
    policy = json.loads((ROOT / f"registry/domains/{site}.json").read_text())
    assert policy["status"] == "reserved"
    validate_prefix_record(_app(site, "AA", "reserved"), {site: policy})
    with pytest.raises(ValueError, match="reservation only"):
        validate_prefix_record(_app(site, "AA"), {site: policy})


def test_all_lsmc_holds_match_m_owners_without_appearing_in_assignments():
    sites = load_records(ROOT)
    entries = load_prefix_records(ROOT, sites)
    owners = {
        row["prefix"]: row["issuer_app_code"]
        for row in entries
        if row["domain"] == "M" and row["status"] == "assigned"
    }
    assert len(owners) == 45
    exported = build_prefix_ownership_payload(entries, sites)["ownership"]
    assert exported["M"] == {app: {"issuer_app_code": owner} for app, owner in owners.items()}
    for site in ("L", "LS", "LSM", "LSMC"):
        held = {
            row["prefix"]: row["issuer_app_code"]
            for row in entries
            if row["domain"] == site and row["status"] == "reserved"
        }
        assert held == owners
        assert site not in exported


def test_export_retains_only_assignments_under_eligible_sites():
    states = ("assigned", "reserved", "retired", "disputed")
    sites = [dict(domain=site, status=s) for site, s in zip("DMQZ", states)]
    entries = [
        _app(site["domain"], letter, state)
        for site in sites
        for letter, state in zip("ABCD", states)
    ]
    assert build_prefix_ownership_payload(entries, sites) == {
        "version": "1",
        "ownership": {s: {"A": {"issuer_app_code": "qeo2"}} for s in ("D", "M")},
    }


def test_prefix_request_and_build_keep_l_valid_without_a_wildcard(tmp_path):
    _document(tmp_path / "registry/domains/LQ.json", _site("LQ"))
    args = ["LQ", "ALL", "--issuer-app-code", "qeo2", "--root", str(tmp_path)]
    assert request_prefix([*args, "--status", "reserved"]) == 0
    assert request_prefix([*args, "--status", "assigned"]) == 2
    (tmp_path / "registry/generated").mkdir()
    index = build_index(tmp_path, stable=True)
    assert [r["domain"] for r in index["domains"]] == ["LQ"]
    assert check_domain(["LQ", "--root", str(tmp_path)]) == 1
    grants = json.loads((tmp_path / "registry/generated/prefix_ownership.json").read_text())
    assert grants == {"version": "1", "ownership": {}}


@pytest.mark.parametrize("filename", ["domains.json", "prefix_ownership.json"])
def test_build_rejects_generated_output_symlinks(tmp_path, filename):
    root = tmp_path / "checkout"
    _buildable_registry(root)
    external = tmp_path / "external.json"
    external.write_text("unchanged", encoding="utf-8")
    (root / "registry/generated" / filename).symlink_to(external)

    with pytest.raises(ValueError, match="non-regular output"):
        build_index(root, stable=True)

    assert external.read_text(encoding="utf-8") == "unchanged"


def test_build_rejects_linked_generated_directory(tmp_path):
    root = tmp_path / "checkout"
    _document(root / "registry/domains/Q.json", _site("Q"))
    (root / "registry/prefixes").mkdir(parents=True)
    external = tmp_path / "external-generated"
    external.mkdir()
    (root / "registry/generated").symlink_to(external, target_is_directory=True)

    with pytest.raises(OSError):
        build_index(root, stable=True)

    assert list(external.iterdir()) == []


@pytest.mark.parametrize(
    "version, records",
    [
        ("0.4.0", [_site("D")]),
        ("0.1.1", [_site("D"), _site("q")]),
        ("0.1.1", [_site("D"), _site("D2")]),
        ("0.1.1", [_site("D"), _site("D")]),
        ("0.1.1", [dict(domain="D", status="unknown")]),
    ],
)
def test_unusable_snapshot_cannot_report_availability(tmp_path, capsys, version, records):
    _document(
        tmp_path / "registry/generated/domains.json",
        {"registry_version": version, "domains": records},
    )
    assert check_domain(["Q", "--root", str(tmp_path)]) == 2
    result = capsys.readouterr()
    assert result.out == ""
    assert "registry error" in result.err


def test_duplicate_field_cannot_overwrite_a_reserved_site(tmp_path, capsys):
    path = tmp_path / "registry/generated/domains.json"
    path.parent.mkdir(parents=True)
    path.write_text(
        '{"registry_version":"0.1.1","domains":['
        '{"domain":"L","domain":"D","status":"reserved"}]}',
        encoding="utf-8",
    )
    assert check_domain(["L", "--root", str(tmp_path)]) == 2
    result = capsys.readouterr()
    assert result.out == ""
    assert "duplicate JSON field" in result.err


@pytest.mark.parametrize("state", [None, "", "unknown", ["assigned"]])
def test_source_builder_refuses_unknown_site_state(tmp_path, state):
    record = _site("Q")
    record["status"] = state
    _document(tmp_path / "registry/domains/Q.json", record)
    with pytest.raises(ValueError, match="domain status"):
        load_records(tmp_path)
