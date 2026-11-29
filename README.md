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

The repository rename does not move the canonical operational rules or change their authority. Continue checking https://htki.de/rules/ before operational work. Until a separately approved migration, those rules remain maintained in `magnetix-cgn/HTKI.website` under `rules/`.

## Initial work

Import and reconcile existing HTKI rules, establish versioned releases and document the flight-chat naming convention (including Flight ID and Zulu time). The existing operational rules must be checked before adopting new conventions. This README is the project introduction, not a replacement for the full rulebook.

## License

Released under the [MIT License](LICENSE).

**Infrastructure Matters.**
