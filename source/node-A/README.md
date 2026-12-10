# Public source snapshot

22,925 original files. Identical payloads are deduplicated; every included path and hash remains in the archive manifest. Private operator/session material is excluded.

From the repository root, assemble the parts with `python tools/restore_archive.py source/node-A/download-index.json`. Restore them into a fresh directory with `python tools/restore_source_snapshot.py source/node-A/node-A-public-sources-reviewed.zip ./restored-node-A`. This is a byte-preserving source snapshot, not a full model/runtime/raw-tensor backup.
