# Registry data and client use

## Public authority

An approved pull request merged into registry `main` records a domain assignment or a holder-approved hosted prefix grant. Public domain registration moved from the EUID package's bundled JSON to this repository. The archived S3 Issuing Authority Directory describes an earlier governance model. [Request guide](../CONTRIBUTING.md) · [Governance](../GOVERNANCE.md)

| Record | Source | Consumer |
| --- | --- | --- |
| Public domain assignment | [Domain records](../registry/domains) | The [generated domain index](../registry/generated/domains.json) lists domain status, holder and prefix authority for availability checks. |
| Hosted prefix grant | [Prefix records](../registry/prefixes) | The [generated ownership map](../registry/generated/prefix_ownership.json) contains assigned prefixes under assigned or reserved domains, keyed by domain and prefix. |
| Issuer authorization | The deployment's domain-policy file and the domain holder's accepted prefix registry | The issuer applies its local policy to the continuing allocator. Private grants remain with the holder until an approved import. |

The public domain index uses a list of records. The Python issuance helper's domain-policy input uses a mapping and may include `reserved_for` or a deployment-specific approval policy. The EUID package ships examples of the local policy and prefix mapping. Its `validate()` function checks the string without a registry.

## Selecting a snapshot

- For the `meridian-euid==1.0.0` domain-availability helper, the published URL points to [registry 0.1.1](https://github.com/lsmc-bio/meridian-registry/blob/0.1.1/registry/generated/domains.json). Pass the local copy explicitly.
- For hosted prefixes, choose an accepted `main` revision that contains the prefix export. The [November 14 revision](https://github.com/lsmc-bio/meridian-registry/blob/0ce9f1fe4e036ec124cdef70786bea89c2290c31/registry/generated/prefix_ownership.json) introduced an empty map. Grant history held elsewhere remains authoritative for those prefixes.
- For a proposed assignment, edit the source record and regenerate the committed indexes. [Contribution instructions](../CONTRIBUTING.md)

## Bootstrap history

The June 2026 bootstrap recorded nine public domains. `M` is reserved for LSMC, `F` is reserved for Inflection, `N` is assigned to Inflection, and `D` is assigned to Daylily Informatics. The registry reserves `Z` for global testing. The old package fixtures include example domains and prefixes. Approved registry records establish public assignments. [Public domain records](../registry/domains)
