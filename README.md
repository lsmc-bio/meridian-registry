# meridian-registry

This repository is the public authority for Meridian domain assignments. Public registration moved here from the JSON files bundled inside `meridian-euid`. Each domain holder controls its prefixes and may choose to record its grants here. The registry reserves **`M` for LSMC** and **`Z` for global testing**. [LSMC reservation](registry/domains/M.json) · [Global testing reservation](registry/domains/Z.json)

Meridian 1.0.0 issues `DOMAIN-PREFIX-BODY-CHECKSUM`. Readers also accept existing `DOMAIN-PREFIX-BODYCHECKSUM` identifiers with their original checksum. Preserve the complete stored string when printing or looking it up. [Published format and Python API](https://pypi.org/project/meridian-euid/1.0.0/)

**Request a domain or hosted prefix by opening a pull request targeting `main`.** The responsible authority approves the request, and the merge records the grant. Requests affecting an existing reservation require its current authority's approval. [Contributing](CONTRIBUTING.md) · [Prefix guide](docs/prefix-registries.md)

Clients use an accepted Git revision when provisioning an allocator. Issuance and validation run locally.

```mermaid
flowchart LR
    Request["Domain or prefix PR"] --> Approval["Maintainer and holder approval"]
    Approval --> Main["Merge to main"]
    Main --> Snapshot["Explicit accepted Git revision"]
    Snapshot --> Issuer["Client's local allocator"]
```

Registry data is governance metadata. Software must not infer object type, workflow behavior, clinical meaning, business logic, or regulatory status from domain or prefix strings.

## Domain Codes

Domain codes follow the Meridian source specification:

- Length: 1-4 characters
- Alphabet: `0123456789ABCDEFGHJKMNPQRSTVWXYZ`
- Forbidden characters: `I`, `L`, `O`, `U`
- Lowercase, whitespace, non-ASCII input, trimming, and character substitution are rejected

## Source records and downloadable indexes

| Use | Source on `main` | Committed output |
| --- | --- | --- |
| Look up a public domain or its holder | [One JSON record per domain](registry/domains) | [Domain availability index](registry/generated/domains.json) |
| Look up a holder-approved hosted prefix | [One JSON record per domain and prefix](registry/prefixes) | [Assigned prefix ownership](registry/generated/prefix_ownership.json) |

The EUID 1.0.0 package exposes the URL of the [domain index at registry tag 0.1.1](https://github.com/lsmc-bio/meridian-registry/blob/0.1.1/registry/generated/domains.json). Its availability helper reads an explicit local copy. Hosted prefix records, the request helper and the prefix export first reached `main` on November 14, 2026. The [accepted prefix snapshot](https://github.com/lsmc-bio/meridian-registry/blob/0ce9f1fe4e036ec124cdef70786bea89c2290c31/registry/generated/prefix_ownership.json) started empty. Existing private grants require a holder-approved import before they appear here.

Contributors regenerate both indexes from the source records using Python 3.11 or newer.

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

For a valid generated index, `0` means available and `1` means the code is already recorded. Invalid input or an unreadable index returns `2`.

## Registered domains

| Domain | Status | Holder or purpose |
|---|---|---|
| `A` | reserved | Registry-reserved; not assigned for issuance in the Meridian source |
| `D` | assigned | Daylily Informatics |
| `F` | reserved | Inflection |
| `M` | reserved | LSMC |
| `N` | assigned | Inflection |
| `W` | reserved | Testing/examples |
| `X` | reserved | Testing/examples |
| `Y` | reserved | Testing/examples |
| `Z` | reserved | Global testing across Meridian deployments, including test fixtures and documentation examples |

## Claim A Public Domain

Open a PR **to `main`** adding one JSON record under `registry/domains/`.
Explain the public holder label and requested assignment. Reserved domains
require approval from the reservation authority or named holder; a request
does not override the reservation. Issues are for discussion only.

First valid approved claim wins, subject to maintainer review for abuse, confusing claims, squatting, or bad-faith submissions.

## Private Claims

A private claim may publish only an assigned status and pseudonymous holder reference. Do not commit private identity mappings, raw emails, phone numbers, or postal addresses to this repository.

See the [private-claims guide](docs/private-claims.md).

## Prefix Registries

A holder may use the four-field records hosted here or maintain a separate public or private registry. Only assigned hosted prefixes appear in the generated ownership map. Missing entries can have existing grants elsewhere. See [prefix assignments](docs/prefix-registries.md) for the holder's adoption and request process.

## Validate a contribution locally

With development dependencies installed and both indexes regenerated, run the repository validator. The [validation workflow](.github/workflows/validate.yml) defines the repository's CI steps.

```bash
python tools/validate_registry.py
```
