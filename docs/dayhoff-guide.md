# How to read a Meridian registry snapshot

An application owner wants to know whether a particular allocator may issue new identifiers. A reader wants to resolve an existing identifier. These decisions use different records. The registry publishes assignments. It holds no inventory of the individual objects an issuer creates.

## Which record answers the question?

| Question | Evidence | Interpretation |
| --- | --- | --- |
| Is a SITE already listed? | [Generated domain index](../registry/generated/domains.json) | The snapshot includes reserved, assigned, disputed and retired SITE records. |
| Why is an APP unavailable? | The holder’s source records, including [hosted prefix records](../registry/prefixes) where applicable | A reservation holds a name. Retired or disputed records preserve its history. |
| Which issuer holds a published APP assignment? | [Generated ownership export](../registry/generated/prefix_ownership.json) | Look up the exact SITE and APP pair and read `issuer_app_code`. |
| Can this installation issue a new key? | The selected assignment plus the holder’s local policy | The installation is responsible for applying the exact authority and allocating a unique key. |
| Which object does a key identify? | The issuing system’s durable binding | Use the complete key and the caller’s authorized lookup context. |

## Why can the two exports differ?

The [index builder](../tools/build_index.py) produces two views of the same approved source. The [ownership projection](../tools/registry_common.py) includes an APP only when the prefix itself is assigned and the containing SITE is assigned or reserved.

| SITE state | Hosted APP state | Included in ownership export? |
| --- | --- | --- |
| Assigned | Assigned | Yes |
| Reserved | Assigned | Yes, with holder policy still required for issuance |
| Assigned or reserved | Reserved, disputed or retired | No |
| Disputed or retired | Any | No |

An absent APP is not evidence that it is free. For a privately managed prefix, consult the domain holder. The domain availability tool answers a SITE question only. Its status 2 means the tool could not determine availability.

## What changes when a request is accepted?

An approved assignment becomes effective when its PR merges into `main`. Consumers select both generated files from the same accepted Git revision. Record that revision separately from the JSON format versions and the identifier specification. A change to a tool release alone does not grant an APP.

See the [contribution process](../CONTRIBUTING.md), [prefix record contract](prefix-registries.md) and [public issuance specification](https://github.com/lsmc-bio/meridian-euid-public/blob/main/SPEC.md#issue).
