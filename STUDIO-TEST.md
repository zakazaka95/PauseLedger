# Studio walkthrough

Deploy `PauseLedger.py` with no arguments. Use two different test accounts A and B and zero transaction value. Let `e` denote [example.json](example.json). Substitute the real address of B and the returned IDs and hashes. `JSON.stringify` denotes the string value to paste in a JSON text argument. The sample labels and expected results are for comparison only.

1. A calls `propose(B, e.elapsed, e.target, e.cap, JSON.stringify(e.events))`. Read `get_ticket(id).hash`.
2. B checks every timestamp, then calls `attest(id, hash)`. The example expects ASK at m0, m1 and m4 and INFO at m3. Expect ON_TIME, with 40 paused and 70 active minutes in both passes.
3. Read `get_ticket(id).receipt_hash`. Call `replay(id, receipt_hash, "[]")` and confirm the interval credits are 35 and 5 minutes.

Wait for each write to finalize before reading its effects. Save the source, deployment address, transaction links, observed decisions and final read. If the live result differs, report it accurately and inspect the stored labels before proceeding.
