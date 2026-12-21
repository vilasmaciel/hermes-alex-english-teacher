# Conversational language teacher for Hermes

**Status: experimental prototype, not ready for installation or catalog submission.** The current implementation depends on private host interfaces and fixed configuration. It does not yet satisfy the portable product contract.

**Voice integration is on hold.** Hermes does not yet save complete live-call transcripts where a plugin can read them (`NousResearch/hermes-agent#174261`). The product will be rewritten from the specification; the code here is a behavioral reference only. See [voice capture validation](SPEC.md#voice-capture-validation-hermes-108-revision-a6a705983d).

Read the [product specification](SPEC.md) for the functional requirements, architecture decisions, review findings and acceptance gates. This repository is the source of truth for the next implementation. There is one product, not a separate edition per teacher, profile or provider.

## What is here

The prototype contains a real-time voice adapter, an optional WebRTC relay and a local loopback test. It does not yet contain the complete journal, evaluator, planner, memory adapters or dashboard. The [example teaching instructions](teacher.example.md) illustrate desired behavior, not an installable configuration.

## Offline development check

In an isolated Python environment on Linux, install the declared relay dependencies and run the synthetic loopback test from the repository root. No live account or learner data is required.

```sh
python -m pip install -r requirements.txt
python tests/loopback.py
```

This test exercises bidirectional messages, transcript assembly and orderly hangup. It does not establish mobile compatibility, complete capture or catalog eligibility.

## Data handling

The optional relay processes audio in memory and writes plaintext transcript data under the active profile. Capture requires informed consent. Interrupted sessions may leave partial files. The prototype does not enforce a retention period. Keep generated data, credentials and deployment settings out of version control. Do not expose public ports.

## Release policy

Official Hermes validation and diagnostics are mandatory before release. Run both against the candidate directory in a disposable environment:

```sh
hermes plugins validate . --json
hermes plugins doctor --ci .
```

Do not bypass failing checks. Follow the [mandatory release gates](SPEC.md#mandatory-hermes-release-gates) before distributing an installable build.
