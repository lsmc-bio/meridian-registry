# Prefix assignments

The domain holder grants prefixes. This repository provides an optional,
Git-backed record of those grants for any Meridian client, including TapDB.
There is no allocation service or runtime discovery protocol.

## Restoring existing objects

| Operation | What the destination needs |
| --- | --- |
| Read or preserve an existing object in an isolated copy | The original identity, owner and source evidence. Keep allocation disabled. |
| Relocate the continuing writer across databases or regions | A fenced source, retained allocation history and authority for the same SITE and APPs. |
| Create a second, independent writer | Its own approved assignment for new objects. Preserve copied identifiers unchanged. |

The [recovery policy](../GOVERNANCE.md#restoration-and-migration) applies to
private and public holders alike. For example, reading an existing LSMC M
object in a test copy makes no claim on M. Validating an M prefix claim or
issuing under M in nonproduction still requires three distinct approval tokens.

## Request a prefix

Use 1–4 uppercase letters from `ABCDEFGHJKLMNPQRSTVWXYZ` for each of
SITE (`domain`) and APP (`prefix`). These rules apply separately to each
field. The owner token `issuer_app_code` can contain digits and lowercase
letters because it is governance metadata.

Start a working branch from current `main`. Prepare one record manually or use
the Python-standard-library helper, substituting the requested values:

```bash
python tools/request_prefix.py DOMAIN PREFIX --issuer-app-code OWNER --status reserved
python tools/build_index.py --stable
```

Use `reserved` to hold a prefix without permitting issuance, or `assigned` to
request issuance authority. The helper creates a new file and refuses to
replace any existing record. It does not commit, push, open a PR, or grant
anything. Success means only that the local request file was prepared.

Open a **PR targeting `main`** with the source record, regenerated outputs,
the reason for the request, and the domain holder's approval. Reserved domains
and prefixes require their existing authority's approval. An existing
reservation keeps its original record and history. The four LSMC sites
`L`, `LS`, `LSM` and `LSMC` have an explicit hold on assignment. A change
to an affected hold requires review of the source record, the corresponding
policy in the validator and schema, and the exact APP grant. Keep the other
holds intact.

An assignment becomes effective when the authorized PR merges into `main`.
The accepted commit is its revision and provenance. A local checkout, branch,
release tag, draft PR, or issue is not itself an assignment. Concurrent requests
are decided against the current `main` record.

## Four-field records

One JSON object lives under `registry/prefixes/<DOMAIN>/<PREFIX>.json`:

| Field | Meaning |
|---|---|
| `domain` | Registered domain controlled by the approving holder |
| `prefix` | One exact 1–4 letter Meridian APP |
| `issuer_app_code` | Existing lowercase owner token for the continuing allocator |
| `status` | `reserved`, `assigned`, `retired`, or `disputed` |

No grant UUID, hostname, password, tenant list, or object inventory is needed.
Do not publish personal data or private infrastructure details. Retain retired
records permanently; do not recycle their prefixes for unrelated objects.

Independent writable databases need separate allocation spaces. Several
processes sharing one native database allocator can share its assignment.
Supported recovery preserves the assignment and allocation history through
existing database recovery controls. Prefixes do not encode object type or tenant.

## Consume an accepted snapshot

Build `registry/generated/prefix_ownership.json` from an explicitly selected
accepted revision. Its `ownership` mapping uses Meridian's existing
`(domain, prefix) -> issuer_app_code` contract. Only assigned prefix records
under assigned/reserved domains are exported. Reserved, retired, and disputed
prefix records remain in the source ledger but confer no issuance authority.

Pass the export through the client's existing explicit prefix-registry input.
Supply the local domain policy independently. The public availability
index is a list of SITE records. The local policy is a map keyed by SITE.
Domain reservation rules still apply, including M's existing LSMC policy.

Clients allocate locally after provisioning, without contacting GitHub for
each EUID. A snapshot reflects its accepted revision; later changes require
an explicit operator update. This is not an instant revocation mechanism.

At registry release 0.3.1 the hosted export contains the 45 assigned APPs
under M. The four LSMC holds account for 180 additional APP records outside
the export. Import other grants only through holder-approved PRs. Existing
private authority remains in place until explicit adoption.

## Other holder registries

A domain record may point to its holder's public registry using
`prefix_registry.mode: public` and an explicit URL. Private or undeclared
registries retain their existing modes and a null URL. Hosting here is optional.
