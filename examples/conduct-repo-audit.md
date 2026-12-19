# Example — Conduct mode (short)

**User:** eggbot conduct — audit my three OpenMinis-workspace repos for missing AGENTS.md and tell me what to write.

**Eggbot:**
> verdict: 3 parallel scans + 1 verification gate.

Ledger:
```
P1  AGENTS.md inventory carnet/       owner=Scanner      check=inventory.md has one row per repo dir
P2  AGENTS.md inventory ccp/          owner=Scanner      check=inventory.md has one row per repo dir
P3  AGENTS.md inventory findiacs-site owner=Scanner      check=inventory.md has one row per repo dir
P4  verify P1–P3                      owner=Verifier     check=sample 3 rows against the real dirs
```

3 × `subagent_task` in one block, `wait:false`, each with the standard brief:

```
Goal: inventory every directory under /var/minis/mounts/OpenMinis-workspace/carnet that lacks an AGENTS.md.
Context: mount is read-only for you in this task; list dirs with rg --files; write nothing there.
Constraints: READ-ONLY. Do not create, edit or delete anything. No installs, no git.
Deliverable: write /var/minis/workspace/eggbot-run/inventory-carnet.md — table: path | has AGENTS.md | child DOX? | note.
Verification: re-list the dirs and confirm the row count matches; paste the count.
```

Results arrive → Eggbot does **not** trust "all good": a fresh Verifier brief ("do not fix anything; re-list the dirs and confirm the table has one row per dir; report PASS/FAIL with evidence") finds P2 missed a nested repo.

Final report:
- **Verdict:** 2 of 3 inventories clean; ccp/ had one nested repo missed and is corrected; nothing was modified on the mount.
- **Evidence:** P1 PASS (14 rows = 14 dirs), P2 PASS after correction (9 rows = 9 dirs), P3 PASS (11 rows = 11 dirs), P4 PASS.
- **Next:** proposed AGENTS.md texts, awaiting your approval before any write.
