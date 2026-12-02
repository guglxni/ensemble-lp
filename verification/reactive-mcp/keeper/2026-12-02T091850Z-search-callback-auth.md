---
capturedAt: 2026-12-02T09:18:50Z
transport: native Hermes MCP tool_call
tool: mcp__reactive_mcp__search_docs
arguments: {query: "callback proxy onlyServiceProvider onlyCallbackSender first address payload authentication deployment order", limit: 8}
sourcePin: Reactive-Network/reactive-docs@a7904f2
---

**OK_DOCS** (proven) — 8 section(s) from the Reactive documentation (Reactive-Network/reactive-docs@a7904f2); best: Callback Contracts › Authorizing Callbacks.

Limits:
- Long sections are excerpted; call get_doc with the slug and anchor for the full text.

## Callback Contracts › Authorizing Callbacks

https://dev.reactive.network/callback-contracts#authorizing-callbacks

The two modifiers answer two different questions, and one is not a substitute for the other.

- `onlyServiceProvider` asks whether the caller is the callback proxy. Without it, anyone can call `myCallback()` directly and pass whatever address they like as the first argument, defeating the second check entirely.
- `onlyCallbackSender(reactive_)` asks whether the injected address is the reactive contract you authorized. Without it, any reactive contract on the network can drive your callback through the legitimate proxy.

Together they establish that the call came through the network and originated from the contract you trust. Use both, always.

- The first argument's name is yours; only its type and position matter. Pass it straight to `onlyCallbackSender` and use it as the sender's identity if you need it.
- Inheriting `AbstractCallback` isn't strictly required. Any contract with a matching function signature will receive the call, but then it has no authentication and no way to pay, so it will accept forged calls and accrue debt it can't settle.
- The proxy checks that the target address has code before calling, reverting with `NotAContract` otherwise. A callback aimed at an address holding no contract never reaches the call stage, and isn't charged.

## Callback Contracts › Deployment Order

https://dev.reactive.network/callback-contracts#deployment-order

Your callback contract needs the reactive contract's address at construction, and the reactive contract needs yours before it can name a recipient. Since `_CALLBACK_SENDER` is immutable, the cycle has to break on the reactive side:

1. Deploy the reactive contract.
2. Deploy the callback contract, passing the callback proxy address and the reactive contract's address.
3. Set the recipient on the reactive contract through an owner-only setter.
4. Fund both. The reactive contract pays for reactive transactions in REACT; the callback contract pays for callbacks in the destination chain's native currency.

Getting `callbackSender_` wrong is unrecoverable. There's no setter, so a mismatched address means redeploying.

## Debugging › Callback Not Arriving

https://dev.reactive.network/debugging#callback-not-arriving

The system contract records every callback posted to a destination chain, indexed by the hash of the reactive transaction that requested it. Start there:

```bash
cast call $SYSTEM_CONTRACT_ADDR "getCallbacks(uint256)((uint256,address,uint256,uint256,uint256,bytes)[])" $REACTIVE_TX_HASH --rpc-url $REACTIVE_RPC
```

Each record includes the destination transaction hash and any error data returned by the destination contract; `err` is empty when the callback succeeded. Validators write these records after delivery, so an empty array means no callback has been recorded yet, not that one failed.

If the callback is missing or failing, check these in order:

- **Gas limit below 100,000.** Requests under the minimum callback gas limit are ignored and never delivered.
- **Recipient in debt.** The callback proxy reverts with `InDebt` before delivery. Fund the callback contract on the destination chain, as described in Reactivate the Contract.
- **Recipient has no code.** The proxy reverts with `NotAContract` when the recipient address holds no contract, for example a wrong address or a contract deployed on a different chain. No charge applies.
- **Gas limit too low for the overhead.** The proxy withholds gas for its own accounting and payment settlement. If too little remains, delivery fails with `InsufficientGas` before the callback method runs.
- **Callback method reverts.** The proxy emits `CallbackFailure` and still charges the recipient. Common causes are a gas limit that covers the overhead but not the method itself, and an authorization check that rejects the call: `onlyServiceProvider` fails when the contract was deployed with the wrong callback proxy, and `onlyCallbackSender` fails when the authorized reactive contract address doesn't match the one requesting the callback. Both addresses are immutable, so a mismatch means redeploying.

Gas limits are set on the reactive side, so a callback contract that keeps failing may need the reactive contract to request a higher `gasLimit` rather than more funding.

## Getting Started › Code Changes

https://dev.reactive.network/#code-changes

Drop the `vm` modifier. Reactive Network no longer runs RVMs, so every transaction executes in a single network and contracts no longer carry dual state. A reactive contract is now an ordinary smart contract that receives reactive transactions from the system contract and subscribes through it. There is no RVM-side component to initialize and no callbacks routed from RVM back to the network.

Reactive transactions now arrive from the system contract, which lets your contract confirm it's been called by the authorized entity rather than a random caller.

Callbacks now go through the system contract instead of being emitted as events. The system contract moved to `0x8888888888888888888888888888888888888888` and exposes `requestCallbackV_1_0`.

The other returned sections were non-load-bearing duplicates on inheritance, funding, and requesting callbacks. Full controlling pages were retrieved with `get_doc` and direct-origin captures.
