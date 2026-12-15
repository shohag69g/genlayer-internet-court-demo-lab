// Deploy AgentDisputeCourt to GenLayer Studionet, then run one demo case.
// Usage: PRIVATE_KEY=0x... SELLER_PRIVATE_KEY=0x... node scripts/deploy.mjs
// (testnet wallets only; seller must differ from buyer — respond() is
//  authorized on-chain to the named seller Address only)
import fs from "node:fs";
import { createAccount, createClient } from "genlayer-js";
import { studionet } from "genlayer-js/chains";

const key = process.env.PRIVATE_KEY;
if (!key) throw new Error("Set PRIVATE_KEY (testnet wallet only)");
const sellerKey = process.env.SELLER_PRIVATE_KEY;
if (!sellerKey) throw new Error("Set SELLER_PRIVATE_KEY (distinct testnet wallet; only it can respond)");
const account = createAccount(key);
const sellerAccount = createAccount(sellerKey);
if (sellerAccount.address.toLowerCase() === account.address.toLowerCase())
  throw new Error("SELLER_PRIVATE_KEY must differ from PRIVATE_KEY (buyer)");
const client = createClient({ chain: studionet, account });
const sellerClient = createClient({ chain: studionet, account: sellerAccount });

async function fees(c = client) {
  const q = await c.estimateTransactionFees({
    leaderTimeunitsAllocation: 100n, validatorTimeunitsAllocation: 200n,
    appealRounds: 0n, rotations: [5n],
  });
  if (q.feeValue > 250000000000000000n) throw new Error("fee quote exceeds 0.25 GEN cap");
  return { distribution: q.distribution, feeValue: q.feeValue };
}
async function wait(hash) {
  const receipt = await client.waitForTransactionReceipt({ hash, waitUntil: "decided", interval: 5000, retries: 90 });
  const tx = await client.getTransaction({ hash }).catch(() => null);
  if (tx?.txExecutionResultName === "FINISHED_WITH_ERROR")
    throw new Error(`tx ${hash} finished with execution error`);
  return receipt;
}

const code = fs.readFileSync(new URL("../contracts/agent_dispute_court.py", import.meta.url), "utf8");
const deployHash = await client.deployContract({
  code, args: ["Internet Court Partner Demo Lab"], leaderOnly: false,
  consensusMaxRotations: 5, fees: await fees(),
});
console.log("deploy tx:", deployHash);
const receipt = await wait(deployHash);
const address = receipt?.data?.contract_address || receipt?.contractAddress || receipt?.to;
console.log("contract:", address);
fs.writeFileSync(new URL("../deployment.json", import.meta.url),
  JSON.stringify({ contract: address, deploy_tx: deployHash }, null, 2));
if (!address) { console.log(JSON.stringify(receipt, null, 2)); process.exit(1); }

// Demo case: buyer claim -> seller response -> AI jury adjudication.
const openHash = await client.writeContract({ address, functionName: "open_case", args: [
  sellerAccount.address,
  "Buyer agent paid 50 USDC for a market research report on GenLayer, promised within 24 hours with sources and a summary table.",
  "The report arrived three days late, half the sections were placeholder text, and no sources were cited at all.",
], value: 0n, consensusMaxRotations: 5, fees: await fees() });
console.log("open_case tx:", openHash); await wait(openHash);

// Respond from the seller wallet: the contract rejects any other sender.
const respHash = await sellerClient.writeContract({ address, functionName: "respond", args: [0,
  "We delivered the full report; the delay came from the buyer expanding the scope twice, and sources were in an appendix link.",
], value: 0n, consensusMaxRotations: 5, fees: await fees(sellerClient) });
console.log("respond tx:", respHash); await wait(respHash);

const adjHash = await client.writeContract({ address, functionName: "adjudicate", args: [0],
  value: 0n, consensusMaxRotations: 5, fees: await fees() });
console.log("adjudicate tx:", adjHash); await wait(adjHash);

const court = await client.readContract({ address, functionName: "get_court", args: [] });
const kase = await client.readContract({ address, functionName: "get_case", args: [0] });
console.log(JSON.stringify({ court, case: kase }, null, 2));
fs.writeFileSync(new URL("../deployment.json", import.meta.url), JSON.stringify({
  contract: address, deploy_tx: deployHash, open_case_tx: openHash,
  respond_tx: respHash, adjudicate_tx: adjHash, demo_case: kase,
}, null, 2));
