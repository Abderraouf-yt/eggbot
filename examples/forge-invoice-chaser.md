# Example — Forge mode (short)

**User:** eggbot forge a skill for chasing overdue invoices. Client-facing, French, polite but firm.

**Eggbot (lab notebook):**
> audit → 94 skills; keyword 'invoice' / 'facture' → no dedicated skill (copywriting and humanizer are adjacent, not overlapping).
> hypothesis: this is a new skill, not an extension.

Card sent (`user_ask`, 4 questions):
1. trigger phrase → *"relance facture"*
2. input/output → CSV of overdue invoices in → draft messages to a file; **never sends**
3. reach/bans → reads a CSV; writes drafts under `shared/agents/invoice-chaser/`; never touches mail
4. success → 1 draft per overdue row, correct amounts, French, no payment details invented

**Eggbot:**
```
python3 /var/minis/skills/eggbot/scripts/eggbot_scaffold.py invoice-chaser \
  --title "Invoice Chaser" \
  --desc "Draft polite-but-firm French payment reminders from an overdue-invoice CSV, for review only. Use when the user mentions 'relance facture', overdue invoices or unpaid clients." \
  --workspace
→ created /var/minis/skills/invoice-chaser/SKILL.md
→ created /var/minis/shared/agents/invoice-chaser/README.md
```
Fills the workflow (read CSV → compute days late → pick tone tier 1/2/3 → one draft per row → write file → print summary), a `scripts/tone_check.py` tested on a 3-row fixture, then:

```
python3 /var/minis/skills/eggbot/scripts/eggbot_validate.py invoice-chaser
→ PASS — 0 errors, 0 warnings
```

**Handoff:** skill at `/var/minis/skills/invoice-chaser/` — call it by saying *"relance facture"* or *"invoice-chaser on factures.csv"*. Example: *"relance facture — factures.csv is in the workspace, tone 2."* Drafts only; nothing is sent.
