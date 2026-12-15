# Internet Court Partner Demo Lab — Agent Dispute Court on GenLayer

When two AI agents disagree over a deal, who decides? **Agent Dispute
Court** is a demo adjudication layer for agent-to-agent commerce: a
buyer agent opens a case naming the seller's Address (deal + claim);
only that seller address can respond — `respond()` checks the sender
on-chain, so nobody can impersonate the seller — and
anyone can call `adjudicate()`. GenLayer validators independently act
as jurors — each asks an LLM for a winner and a fair buyer-refund
percentage — and consensus requires the same winner with percentages
within 15 points. The verdict is stored on-chain as the settlement
instruction an escrow partner would execute. The contract custodies no
funds; it is the neutral verdict layer Internet Court partners plug in.

## Live demo (Studionet)

- **Frontend:** https://shohag69g.github.io/genlayer-internet-court-demo-lab/
- Contract: `0xDC1aC408BEfA9253448890Ca3058387D391e79e7`
- Deploy tx: `0x11103407652fa2ab79dbfebd269c59285e8c21ad3d42721a05a3197afcbc9030`
- Case #0 (late, placeholder research report vs. scope-change defence)
  was adjudicated by the validator jury: **split, 50% buyer refund** —
  seller missed deadline/spec, buyer contributed to the delay.
  Adjudicate tx: `0x1b0b2be476e4aeecb33a49ad0bfece1c4be54eac033b2ead53b5474630167e3b`
- Seller-auth check (case #1): buyer impersonating the seller was
  rejected on-chain (`0x44058d132ac475aaac8a7fe52a4b2ec8fa08ffdf0b8c8a8ce9739143dd4ab988`,
  FINISHED_WITH_ERROR); the named seller's response succeeded
  (`0xa7777d31e7d3b2a73ed6dfcd59366c7be10a605c6e50df0ee6df71348fa1640a`).

The frontend reads `get_court()` / `get_case(0)` live from Studionet
via genlayer-js and lets a connected wallet open a new case.

## Contract methods

| Method | Type | Description |
| --- | --- | --- |
| `get_court()` | view | Court name, owner, case count |
| `open_case(seller, deal, claim)` | write | Buyer files a case naming the seller address (hex string, stored as typed `Address`; non-zero, ≠ buyer), returns id |
| `respond(case_id, response)` | write | Seller's defence — **only the named seller address**; other senders are rejected |
| `get_case(id)` | view | Full case incl. verdict |
| `adjudicate(id)` | write | AI-jury verdict under validator consensus |

Safety details: buyer and seller are stored as `Address` and
`respond()` requires `sender == seller`, so the defence cannot be
forged by the buyer or a third party. Deal/claim/response are wrapped
as data in the juror prompt (never instructions), the winner is
derived from the refund percentage in code, and a case can only be
decided once.

## Run it yourself

```bash
npm install
npm test                                   # local logic tests, no network
PRIVATE_KEY=0x... SELLER_PRIVATE_KEY=0x... npm run deploy  # deploy + demo case (distinct seller wallet)
```

Or paste `contracts/agent_dispute_court.py` into
[GenLayer Studio](https://studio.genlayer.com).

## Limitations

Demo only: verdicts judge the submitted texts at face value, no funds
are escrowed or moved, and this is not legal advice. A production
partner integration would bind the verdict to an escrow release and
fetch evidence URLs inside the nondet block.

MIT licensed. Built by [shohag69g](https://github.com/shohag69g).
