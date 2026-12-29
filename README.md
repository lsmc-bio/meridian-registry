# meridian-registry

Public Meridian domain registry and optional domain-holder prefix registry.

[Meridian EUID 2.0.0](https://github.com/lsmc-bio/meridian-euid-public/blob/main/SPEC.md#issue)
calls a domain **SITE** and a prefix **APP**. The JSON fields retain their
names `domain` and `prefix`. The SITE holder governs APP assignments.

**Request a domain or prefix by opening a pull request targeting `main`.**
This includes reserved domains and prefixes. A grant takes effect only when
the responsible authority approves it and the PR merges. An issue, local file,
branch, release tag, or open PR is not an assignment.

Clients provision JSON from a selected Git revision and allocate offline.
See [How to read a Meridian registry snapshot](docs/dayhoff-guide.md) for
the difference between a listed SITE, an assigned APP and a local grant.
See [Contributing](CONTRIBUTING.md) and the
[prefix guide](docs/prefix-registries.md).

```mermaid
flowchart LR
    Request["Domain or prefix PR"] --> Approval["Maintainer and holder approval"]
    Approval --> Main["Merge to main"]
    Main --> Snapshot["Explicit accepted Git revision"]
    Snapshot --> Issuer["Client's local allocator"]
```

Registry data is governance metadata. Software must not infer object type, workflow behavior, clinical meaning, business logic, or regulatory status from domain or prefix strings.

## SITE and APP spelling

The registry tools use the Meridian 2.0.0 Base23 alphabet for **both**
fields. Each contains one to four uppercase ASCII letters.

```text
ABCDEFGHJKLMNPQRSTVWXYZ
```

`L` is valid anywhere in either field. Digits, I, O, U, whitespace and
lowercase fail without substitution. Holder references and issuer tokens
have their own syntax.

The [LSMC reservation](https://github.com/lsmc-bio/meridian-registry/pull/8)
covers four exact sites, `L`, `LS`, `LSM` and `LSMC`. It has no wildcard
effect. Each holds the same 45 APP codes and owners as `M`. All 180
pairs remain reserved and excluded from the assignment export. The 45
existing `M` assignments remain in force. Changing one hold requires a
holder-approved allocation change for that exact scope.

## Choose a snapshot

Select both generated files from one explicitly accepted Git revision.
The tag identifies the tool release. Each JSON version identifies its
own structure. The EUID specification governs the letters.

| Input | Version | Use |
| --- | --- | --- |
| [SITE index](registry/generated/domains.json) | `registry_version` = `0.1.1` | Look up all published SITE states, including reserved, retired and disputed sites. |
| [APP export](registry/generated/prefix_ownership.json) | `version` = `"1"` | Find the named owner of each assigned pair under an eligible SITE. |
| Holder policy | Selected by the operator | Authorize the exact allocator, SITE and environment. Supply this locally. |

The [source records](registry/prefixes) retain every hosted APP state.
An APP missing from the export may be held, retired, disputed or privately
managed. Never treat absence as availability. Incompatible codes fail the
build instead of disappearing from the index. Keep historical keys and
older snapshots with their original contract.

## Build the public files

Source records live in `registry/domains/<DOMAIN>.json`.

Prefix source records live in `registry/prefixes/<DOMAIN>/<PREFIX>.json`.
Generated outputs are `registry/generated/domains.json` and
`registry/generated/prefix_ownership.json`. Build both from source records:

```bash
python tools/build_index.py --stable
```

## Check Availability

Install development dependencies, then run:

```bash
python -m pip install -r requirements-dev.txt
python tools/check_domain.py Q
python tools/check_domain.py D
```

Exit codes:

- `0`: valid and available
- `1`: valid but unavailable
- `2`: invalid input or registry error

The tool reads the complete SITE index before reporting availability.
An unsupported index version, unrecognized state, invalid SITE, duplicate
SITE or repeated JSON field makes the snapshot unusable. Exit code `2`
leaves availability undetermined. Use a valid, explicitly accepted revision
before submitting a claim.

## Current Bootstrap Records

| Domain | Status | Holder or purpose |
|---|---|---|
| `A` | reserved | Registry-reserved; not assigned for issuance in the Meridian source |
| `D` | assigned | Daylily Informatics |
| `F` | reserved | Inflection |
| `L` | reserved | LSMC |
| `LS` | reserved | LSMC |
| `LSM` | reserved | LSMC |
| `LSMC` | reserved | LSMC |
| `M` | reserved | LSMC HQ production |
| `MA` | reserved | LSMC user acceptance testing |
| `MD` | reserved | LSMC general development |
| `MP` | reserved | LSMC production backup |
| `MS` | reserved | LSMC staging |
| `MT` | reserved | LSMC test environment |
| `N` | assigned | Inflection |
| `W` | reserved | Testing/examples |
| `X` | reserved | Testing/examples |
| `Y` | reserved | Testing/examples |
| `Z` | reserved | Testing/examples/development/documentation fixtures |

The [registry history](docs/implementation-notes.md) records the original
bootstrap decisions. The public source records govern current allocations.

## Claim A Public Domain

Open a PR **to `main`** adding one JSON record under `registry/domains/`.
Explain the public holder label and requested assignment. Reserved domains
require approval from the reservation authority or named holder; a request
does not override the reservation. Issues are for discussion only.

First valid approved claim wins, subject to maintainer review for abuse, confusing claims, squatting, or bad-faith submissions.

## Private Claims

A private claim may publish only an assigned status and pseudonymous holder reference. Do not commit private identity mappings, raw emails, phone numbers, or postal addresses to this repository.

See `docs/private-claims.md`.

## Prefix Registries

Prefix registries are optional and controlled by the domain holder. A holder
may use this repository's four-field prefix records or explicitly declare its
own public/private registry. Hosted assignments require holder approval in a
PR to `main`; hosting files does not transfer the holder's authority.

Only holder-approved claims appear here. Existing private assignments stay
with their holders unless explicitly published.

See `docs/prefix-registries.md`.

## Validate Locally

```bash
python -m pip install -r requirements-dev.txt
python tools/build_index.py --stable
python tools/validate_registry.py
python -m pytest
git diff --exit-code
```
