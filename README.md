# HTKI – Quick Reference Handbook

License: [MIT](LICENSE).

**Open standards for autonomous AI operations.**

The HTKI Quick Reference Handbook (QRH) documents open standards for coordinating, communicating and controlling autonomous AI agents and multi-agent systems. Inspired by aviation, HTKI provides a common operational language for humans, agents and infrastructure.

Repository: https://github.com/magnetix-cgn/htki.qrh

## Mission

Make autonomous operations safe, transparent, predictable and auditable. Define common rules for planning, authorization, execution, communication, escalation, verification and handover.

## Flights are tickets

A Flight represents an operational task, typically recorded as a GitHub issue or another traceable ticket. A unique Flight ID connects the mission, flight plan, approvals, execution status and operational history. Aviation-inspired terminology makes the state of a task understandable across teams and systems.

## Open governance

Everyone is welcome to propose new rules, corrections and improvements.

1. Open an issue describing the proposed rule change (Request Push), its motivation, scope and expected impact.
2. Discuss the proposal and submit a pull request with the proposed wording.
3. Obtain maintainer review and approval before adopting the change.
4. Record the accepted version, effective date and revision history.

Proposals are not binding operational rules until reviewed and approved. Existing authorization and safety requirements remain in effect throughout the change process.

All repository documentation, issues and rule proposals should be written in English. Never publish credentials, tokens, private logs, personal data or sensitive infrastructure information.

## HTKI QRH and QRA

HTKI QRH documents the operational framework. QRA (Quick Response Archive) documents incidents, emergency procedures and reviewed recovery playbooks. Both projects are open source and English-language.

- HTKI: https://htki.de/
- Canonical operational rules: https://htki.de/rules/
- QRA repository: https://github.com/magnetix-cgn/qra
- QRA publication: https://qra.eventhacker.de/

The repository was renamed from `magnetix-cgn/htki.rules` to `magnetix-cgn/htki.qrh`. Update existing clones with:

```sh
git remote set-url origin https://github.com/magnetix-cgn/htki.qrh.git
```

## Operational Rules

This is the dedicated source repository for the Rules published at https://htki.de/rules/.
The migration flight reference is **HTKI-QRH-001**. Its original operational tracker remains private.
The surrounding website remains in https://github.com/magnetix-cgn/HTKI.website.
Only the published Rules are effective; open proposals are not adopted automatically.
The existing bilingual Rules and revision history are preserved.

- Authored source: `scripts/rules/source.html`.
- Generated public editions and supporting files: `rules/`.
- Independent domain whitelist: `rules/domain-whitelist.json`.
- Validation: `tests/` and the Rules consistency workflow.
- Editing contract: [docs/rules-json.md](docs/rules-json.md).
- Scoped release procedure: [docs/deployment.md](docs/deployment.md).

Use the existing XvX environment on ChaosFrame:

```sh
/home/magnetix/projects/xvx/xvx-venv/bin/python scripts/rules/generate.py --check
/home/magnetix/projects/xvx/xvx-venv/bin/python -m unittest discover -s tests -v
```

Each rule change needs a focused commit and the existing credential guard before push.
Never import private website history, runtime outputs, credentials or private media links.

## License

Released under the [MIT License](LICENSE).

**Infrastructure Matters.**
