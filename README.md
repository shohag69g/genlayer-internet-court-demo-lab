# Internet Court Partner Demo Lab — Agent Dispute Court on GenLayer

When two AI agents disagree over a deal, who decides? **Agent Dispute
Court** is a demo adjudication layer for agent-to-agent commerce: a
buyer agent opens a case (deal + claim), the seller agent responds, and
anyone can call `adjudicate()`. GenLayer validators independently act
as jurors — each asks an LLM for a winner and a fair buyer-refund
percentage — and consensus requires the same winner with percentages
within 15 points. The verdict is stored on-chain as the settlement
instruction an escrow partner would execute. The contract custodies no
funds; it is the neutral verdict layer Internet Court partners plug in.

## Live demo (Studionet)

- **Frontend:** https://shohag69g.github.io/genlayer-internet-court-demo-lab/
- Contract: `0xbcE1AF98f225cB3ED52865A12326204F474fC5B2`
- Deploy tx: `0xf64a20f9856091f80a6b19d38eca68f8b3288dc90a4f79f069df3d8531d5f5b2`
- Case #0 (late, placeholder research report vs. scope-change defence)
  was adjudicated by the validator jury: **split, 50% buyer refund** —
  seller missed deadline/spec, buyer contributed to the delay.
  Adjudicate tx: `0x84f43c4d555884207f93cbd1b23e085486507ce256c6dfd01663ba2907f6676b`

The frontend reads `get_court()` / `get_case(0)` live from Studionet
via genlayer-js and lets a connected wallet open a new case.

## Contract methods

| Method | Type | Description |
| --- | --- | --- |
| `get_court()` | view | Court name, owner, case count |
| `open_case(seller, deal, claim)` | write | Buyer files a case, returns id |
| `respond(case_id, response)` | write | Seller's defence |
| `get_case(id)` | view | Full case incl. verdict |
| `adjudicate(id)` | write | AI-jury verdict under validator consensus |

Safety details: deal/claim/response are wrapped as data in the juror
prompt (never instructions), the winner is derived from the refund
percentage in code, and a case can only be decided once.

## Run it yourself

```bash
npm install
npm test                                   # local logic tests, no network
PRIVATE_KEY=0x... npm run deploy           # deploy + demo case on Studionet
```

Or paste `contracts/agent_dispute_court.py` into
[GenLayer Studio](https://studio.genlayer.com).

## Limitations

Demo only: verdicts judge the submitted texts at face value, no funds
are escrowed or moved, and this is not legal advice. A production
partner integration would bind the verdict to an escrow release and
fetch evidence URLs inside the nondet block.

MIT licensed. Built by [shohag69g](https://github.com/shohag69g).
