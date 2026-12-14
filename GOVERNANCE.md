# Governance

This repository records public domain assignments and may host prefix
assignments approved by the relevant domain holder.

## Domain States

SITE and APP follow the [Base23 spelling rules](README.md#site-and-app-spelling).
Use the complete key with external context for lookup. Only allocation
governance uses the registered pair. A valid spelling grants no authority.

- `reserved`: unavailable for general claims.
- `assigned`: controlled by the listed public or private holder.
- `retired`: no longer issued, but lookup-valid forever.
- `disputed`: unavailable while maintainers resolve the claim.

Retired domains and prefixes remain permanently recorded and are never
reassigned to unrelated issuers. Transfers preserve allocation history.

## Claim Review

Requests for domains and prefixes, including reserved ones, must be PRs to
`main`. The first approved and merged assignment wins. A pending PR reserves
nothing. Maintainers review domain claims; domain holders approve hosted prefix
claims. Reserved namespaces need their existing authority's approval.

Git records the accepted change and history. Review competing requests against
the current `main` record; never resolve a conflict by replacing a grant with an
unrelated owner. Existing GitHub access and review controls provide the authority
mechanism. The helper scripts do not authenticate a holder or stop an
administrator deliberately bypassing that process.

Registry records are not legal identity proof, security proof, clinical certification, regulatory certification, or an endorsement of the holder.

## Public And Private Holders

Public holder records may show a public label and stable holder reference.

Private holder records use `holder.visibility: "private"`, a
`holder_<CROCKFORD>` pseudonymous holder reference, and `public_label: null`.
The holder reference retains its distinct alphabet and never appears in
the EUID. Private identity mappings stay outside the repository.

No registry JSON record may contain raw emails, phone numbers, or postal addresses.

## Prefix Authority

Once a domain is assigned or reserved for a holder, that holder controls its
prefixes. Hosting records here does not transfer that authority.

Prefix registries may be hosted here, public elsewhere, private, or undeclared.
A holder explicitly adopts this registry before using it for new grants,
accounting for existing reservations. Software does not discover historical
installations or automatically import claims.

The owner token identifies one continuing allocator, not merely a software
product. Independent writable databases need distinct domain/prefix assignments.
Processes sharing one native allocator may share its assignment.

### Restoration and migration

A backup, replica or relocation preserves the identity of the same objects.
Reading or copying those records makes no SITE or APP claim. Keep the exact
identifiers, declared versions, original owner, lineage and allocation history.
A historical copy may be inspected without presenting an active issuance
policy. It must prevent application writes and allocation, including through
legacy writers. A storage location or a copy of a registry confers no grant.

A replacement writer retains the same continuing allocator only after the
prior writer has been fenced, all issued and reserved numbers have been
accounted for, and the destination satisfies the current holder policy.
A copy made while the source remains writable cannot establish that handoff.
Independent writers require separate assignments. Existing prefix-claim and
nonproduction approval rules apply whenever claims are validated or new
identifiers are issued.

Provision from an explicit accepted revision. Issuance stays local and may
continue offline; a registry edit is not an instant remote revocation.

Software must not infer object type, workflow state, assay meaning, clinical meaning, business logic, or regulatory status from domain or prefix strings.
