# Evidence custody procedure

**Update 2026-11-30:** the owner authorized the local part. One encrypted local package was built and its restore compared file by file; see `tasks/AI-SDLC-LITE-FREEZE-PREPARATION-001/RESULT.md`. Offline and remote destinations, the owner key step and index status changes remain open. The status table below predates the package.

Obligation: offline and remote restricted copies verified by **2026-12-27** (OD-36); recommended working target 2026-12-20. Anchors: `docs/engineering/EVIDENCE_INDEX.csv`. Locations, file lists and key handling details are held only in the private custody inventory of this mission.

## Status on 2026-11-30 (this workstation; digests only, nothing decrypted)

| Index status | Entries | Checked |
|---|---|---|
| `LOCAL_ENCRYPTED_EXCEPTION` | 21 | 17 local manifests and their members match; the encrypted package file matches its anchor; 3 not separately found, not checked |
| `LOCAL_UNPROTECTED_PENDING` | 22 | 20 earlier entries and the 2 added here: manifests and members match |
| `LOCAL_ENCRYPTED_PENDING` | 1 | independent-review set of PR #54: ciphertext digests match; contents not opened, restore not tested |
| `LOCAL_RESTRICTED_EXCEPTION` | 1 | manifest and members match |
| `REMOTE_PRIVATE_VERIFIED` | 8 | local copies match; the remote was not read |
| `MISSING_OR_UNKNOWN` | 6 | not found; not reconstructed |

A matching digest shows unchanged bytes, not true content or a recoverable backup. Local plaintext also exists for many entries under the encrypted exception. Further local packages have no index row.

## Procedure

1. **Approve** the set (everything above that exists, plus unindexed packages and this mission's), two destinations (one offline medium, one remote private store suited to the class) and who holds the decryption keys. `CONFIDENTIAL` material goes to restricted encrypted storage only (`SECURITY.md`), never the companion repository.
2. **Separate keys.** Keep every decryption key and passphrase apart from the ciphertext and outside any Git work tree; back the key up, since copies without it are unrecoverable. Move evidence that sits in ignored directories of a work tree to restricted storage first: a Git clean would delete it.
3. **Package** plaintext sets with a manifest, encrypted to the owner's key; carry existing ciphertext unchanged.
4. **Verify source** digests, then copy to both destinations and verify each copy's ciphertext digest.
5. **Restore test, from each destination separately:** on an owner-controlled machine, into a new restricted directory outside Git: decrypt, check each plaintext manifest against its index anchor, run `sha256sum -c` on members. Record date, destination, result and failures. Delete only the temporary decrypted output.
6. **Update the index** status only for entries that passed, by an authorized change.
7. **Delete no original.** Retention and later cleanup need a separate decision.

If the date cannot be met, record that before it passes and decide on a new exception; the current one ends on 2026-12-27.
