# PauseLedger

[Live contract](https://explorer-studio-dev.genlayer.com/address/0x337400c02F9Bb5baEf6DF7E5CabB2D1851A65FAC) · [Finalized transactions](DEPLOYMENT.md) · [Demo data](evidence/basic-demo.json)

A ticket took 110 minutes. Support asked twice for the same file, then later needed the export size. How much of the delay counts against the service target? Two reminders during one wait should earn one period of excluded time.

## What both parties agree to

The provider locks elapsed minutes, the inclusive service target, a total pause cap, the customer address and a strictly ordered timeline. Staff notes carry text. Customer replies carry only a tick and a true flag. By policy, any reply restarts the clock, even if incomplete. The customer signs off by submitting the exact proposal hash through `attest`. Without that account's consent the log stays proposed.

GenLayer validators read every staff note and distinguish a concrete blocking request from an update or an ambiguous note. They compare every label, the full prompt fingerprint and the same contract-bound proposal hash. The prompt leaves out money, deadlines, timestamps and the target. A malformed answer or disagreement cannot produce a usable result.

## Why two passes suffice

Each qualifying request covers the interval from its timestamp to the next reply or closure. The union only grows as more requests qualify. Clamping the total to the agreed cap preserves that ordering. Counting all ambiguous notes gives the minimum active time. Counting none gives the maximum. A target equal to active time passes.

- `ON_TIME` means even the largest active time fits.
- `LATE` means even the smallest active time exceeds the target.
- `REVIEW` means at least one uncertain note can change the answer.

For the fixture, the first interval is [10,45). The reminder at minute 24 adds zero. The interval [88,101) contributes five minutes before the cap runs out. That leaves 70 active minutes. `replay` uses zero-based event positions to explore any subset of uncertain requests, without another model call or a change to the record.

## Scope

Use 1–16 events and up to 350 UTF-8 bytes per staff note. All times are integer minutes, at most 43,200. Complete prompts must fit 12,288 bytes. The parties attest to the timeline and its completeness. The contract cannot detect omitted messages or authenticate a helpdesk export. Use synthetic or public content only. It computes elapsed service time without transferring funds.

## Check it locally

Run `python -B test_contract.py -v` with Python 3.12 in this directory. The tests run the contract with in-memory storage, controlled model outputs and independent leader and validator calls. They check the decision logic. They do not establish model accuracy or live consensus.

[Contract source](PauseLedger.py) · [Example](example.json) · [Studio walkthrough](STUDIO-TEST.md) · [GenLayer prompt API](https://docs.genlayer.com/developers/intelligent-contracts/features/calling-llms)
