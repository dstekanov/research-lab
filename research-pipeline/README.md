# Local research queue

The controller uses the Python standard library. Run these examples in this directory with Python 3.11. The original package credited Ihor Kendiukhov's research workflow and referenced [this research protocol](https://github.com/dstekanov/agent-engineering-from-scratch/blob/main/research/PROTOCOL.md). This edition changes validation, runtime handling and record format. Start a fresh queue here and keep any v1 histories with their original reader.

## Desktop or manual handoff

```sh
python3 -m unittest discover -v
python3 lab.py start
python3 lab.py status
python3 lab.py next BR-001
```

Start seeds the question from topic.md once. Read TASK.md in the returned directory and all of context/. Save only the current role's English report in report.md. Keep code and small measurements in artifacts/. Use the required headings, even for a concern. Start with READY for a completed step including a valid null, CONCERN for a substantive problem, or BLOCKED with the exact missing resource and remedy. Inspect the work, then run `python3 lab.py submit BR-001`. Repeat next and submit for each available stage. Use fresh reviewer contexts when available and disclose shared context. A structural check cannot validate scientific claims.

## Optional Codex CLI

Verify the selected executable with `codex --version`, `codex login status` and `codex exec --help`. Only use a ChatGPT subscription with available included usage. If uncertain, use manual handoff. The following command sends the current task and may consume subscription usage. Choose an absolute CLI path and a model available to the account.

```sh
python3 lab.py run BR-001 --steps 1 --codex "$CODEX_BIN" --model "$CODEX_MODEL"
```

The controller requests ephemeral ChatGPT login mode, skips user configuration, removes API key overrides and captures the last message. It never retries against another provider. Inspect failures in the private workspace. Do not treat a successful formatting probe as a completed role. Sandbox mode is read-only except for execution and audit. Filesystem isolation depends on the host. Keep unrelated private files away from CLI sessions. The model needs local, approved context and cannot be assumed to have network access.

## Decisions

| After | Gate | Permitted action |
|---|---|---|
| Scout and plan | approve | approve the frozen scope or stop |
| Execution, audit, assessment, referee, ideas and strategy | decide | stop, branch or write after a READY referee |
| Draft and check | final | revise, finish after a READY check or stop |
| Missing evidence or blocked review | blocked | retry with a reason or stop |

Use `python3 lab.py decide ID ACTION "reason"` only with the relevant authority. Each retry receives a new number. A changed endpoint after observing outcomes needs a new question. Use `python3 lab.py new ID "question" --parent PARENT --kind exploration` for an authorized follow-up. Confirmation needs untouched data. No decision command publishes anything.

## Records and recovery

Use one writer per thread. Stage only reviewed, non-sensitive files in inputs/ID before preparing the next task. Context is a snapshot. A workspace with partial logs must be inspected before a retry. Preserve failures and use the manual BLOCKED route for an interrupted run with intact inputs. Each record and each combined context has a 12,000,000 byte limit. Use versioned references for large files.

Event directories under threads/ include file digests, the preceding event digest and a checksum for the event itself. They detect accidental edits and cannot protect against coordinated rewriting or truncation. Retain separate backups and commit reviewed plans. Audit context omits execution narratives. Assessment omits audit reports. This separation does not ensure independent reviewers.

`python3 lab.py export BR-001` writes a private, versioned draft. Review all text, provenance and permissions before transferring selected files into research/. Exclude work/, inputs/, threads/ and exports/ from publication. Append new records to the log without replacing earlier entries.
