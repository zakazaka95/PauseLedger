# PauseLedger on Studio Devnet

[Deployed contract](https://explorer-studio-dev.genlayer.com/address/0x337400c02F9Bb5baEf6DF7E5CabB2D1851A65FAC) · chain 61997 · two isolated test accounts · zero transaction value

All 3 transactions finalized with accepted consensus.

- [deployment](https://explorer-studio-dev.genlayer.com/tx/0xca6fc8a47492aaa0ddfa246ad332a9f5b36b1519afe32df12952632492814664)
- [propose](https://explorer-studio-dev.genlayer.com/tx/0xec6aac8f851438de45933494c67d3af6e5dfd3c75d5b386da347e44a278d2444)
- [attest](https://explorer-studio-dev.genlayer.com/tx/0xf1ca59494954d39b96b1d0519325e097573aa03d2d84afb16862cde58b67f32f)

In Studio ticket 0, the reminder added no extra time. The customer attested to the log. A replay excluded 35 minutes for the file and 5 for the size choice, leaving 70 active minutes against an 80-minute target.

Read get_ticket(0), then call replay(0, receipt_hash, "[]") with the stored receipt hash.

[Recorded states and readbacks](evidence/basic-demo.json) · [Reproduce with the example](STUDIO-TEST.md)

Source SHA-256 · d5e2cb9c7622043e3d4afb5b6eb0b6063072364f6219480f0cddbcedb545d970
