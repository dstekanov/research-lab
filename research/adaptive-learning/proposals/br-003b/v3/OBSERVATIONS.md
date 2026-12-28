# Future private data contract

UTF-8 JSON lines, schema revision 2. Table names and field types below are normative. Required fields never silently default. IDs are opaque strings. UTC is RFC 3339. Store rendered inputs and outputs privately subject to retention permission. Keep provider keys and private reasoning out of the record. Source hashes use SHA-256 over actual bytes.

| Relation and key | Fields and integrity |
|---|---|
| allocation (family) | split enum tuning, pilot or locked, law revision string, tape commitment digest, family order integer, assigned R integer, arm permutation and branch order arrays, planned slots count integer. Entire family in exactly one split. |
| ledger (family, path, t) | private path I/P/S, t integer 1…26, symbol string, bit integer, prescribed majority bit, completed prefix digest, planned reveal order. These hidden fields never enter solver messages. |
| node (family, arm, repeat, opaque node) | t, ordered path membership array, parent node or null, initial and final store digests, raw history digest, rendered envelope digest, ledger token offsets, start, end and actual reveal UTC, first output string or null, parsed probability or null, failure enum valid, malformed, timeout, refusal, infrastructure or invalid_design. Unique per visible prefix. |
| request (node, index) | revision, fingerprint or unknown, order, input digest, message reference, tool schema digest, previous call reference or null, attempted UTC, latency milliseconds, input, cached subset, output, reasoning subset, billed USD or unknown, dispatch status, retry link or null. Retry requires proven pre-dispatch failure. |
| operation (node, index) | request ID, name, argument reference, prior version ID or null, return bytes reference, new version ID or null, commit bool, input/output byte counts, visibility order. No cross-family or sibling references. |
| score (family, path, arm, repeat, t) | node ID, scheduled bool, first loss, invalid bool, bounds, use bool, eligibility flags. Expand shared nodes without extra calls. Never count a path as a new family. |
| family (family) | five contrasts, severe enum yes/no/unknown, missing flags, use bool and bounded sensitivity endpoints. Require every allocated slot or explicit failure. |
| annotation (opportunity, reader) | shuffled ID, code, payload references, uncertainty flag, frozen UTC, adjudication ID or null. Reader key kept separately. |

Check joins, unique keys, branch hashes and assignments against an immutable allocation before revealing any endpoint. Emit aggregate denominators, contrasts, uncertainty, token distribution and violations. No raw histories in public Git.

Log every state-dependent return including sorted key/version arrays, unsuccessful accesses, occupancy and blank-shadow response computed locally with the same arguments. Track read qualifications before each primary branch separately, including reads on shared ancestors. A diagnostic clone needs an assignment ID, linked source version, planned intervention, random order, resulting mask, same-render indicator and independent failure receipt. Lock records before reviewing responses. Unknown retention authorization or inability to reconstruct receipts blocks qualification.
