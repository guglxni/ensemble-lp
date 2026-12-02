---
capturedAt: 2026-12-02T09:18:50Z
transport: native Hermes MCP tool_call
tool: mcp__reactive_mcp__get_doc
arguments: {slug: reactive-contracts, anchor: requesting-callbacks}
sourcePin: Reactive-Network/reactive-docs@a7904f2
---

**OK_DOCS** (proven) — Reactive Contracts › Requesting Callbacks (https://dev.reactive.network/reactive-contracts#requesting-callbacks).

# Reactive Contracts

Source: https://dev.reactive.network/reactive-contracts

## Requesting Callbacks

Reacting to an event only changes state on Reactive Network. To act on another chain, ask the system contract to post a callback. This is what `ISystemContract` is imported for, since naming the configuration struct writes that identifier into your own file.

```solidity
enum CallbackVersion { V_1_0 }

function requestCallback(CallbackVersion version_, bytes memory config_) external;
function requestCallbackV_1_0(CallbackConfiguration_V_1_0 memory config_) external;

struct CallbackConfiguration_V_1_0 {
    uint256 chainId;    // destination network
    address recipient;  // target contract on the destination chain
    uint64 gasLimit;    // execution gas limit
    bytes payload;      // ABI-encoded function call
}
```

Reach for `requestCallbackV_1_0()`, which takes the struct directly with no manual encoding or version flag. `requestCallback()` is the generic entry point for choosing a version at runtime, taking configuration ABI-encoded to match it, and reverting with `InvalidCallbackVersion` on anything it doesn't recognize. Both share one code path, since the typed wrapper encodes your struct and calls the generic method with `CallbackVersion.V_1_0`. That's the only version today; future callback types each get their own, with a matching typed wrapper.

> **Note**
>
> **Reserve the first argument of your payload**
>
> Reactive Network replaces the first 160 bits of the payload with the address of the reactive contract that requested the callback, so the destination can authenticate the sender. Your payload has to declare an `address` there and pass `address(0)` as a placeholder, whatever you name it in Solidity. Forgetting it is the most common way to break a callback.

```solidity
uint64 private constant CALLBACK_GAS_LIMIT = 1000000;

function _requestCallback(uint256 chainId_, address recipient_, uint256 value_) internal {
    bytes memory payload = abi.encodeWithSignature(
        "myCallback(address,uint256)",
        address(0),
        value_
    );

    SYSTEM.requestCallbackV_1_0(ISystemContract.CallbackConfiguration_V_1_0({
        chainId: chainId_,
        recipient: recipient_,
        gasLimit: CALLBACK_GAS_LIMIT,
        payload: payload
    }));
}
```

- Requesting a callback doesn't require an incoming event. It's an ordinary call on `SYSTEM`, so a plain external method can do it too, though most requests come from inside `react()`.
- Callbacks are billed to the recipient on the destination chain, in that chain's native currency, not to the reactive contract that requested them. A recipient in debt receives nothing, and a failed callback still costs it. See [Callback Contracts](/callback-contracts).
- Set `gasLimit` to cover the destination call. The proxy reserves overhead for charging on top of it, and a limit that's too tight surfaces as a `CallbackFailure` event rather than a revert you can catch.
- The recipient's address has to be known before you can call it, while the recipient usually needs your contract's address to authenticate the callback. Deploy the reactive contract first, then the recipient with that address, then set the recipient on the reactive contract through an owner-only setter.
- Emitting a `Callback` event still works for contracts that already rely on it, but it's deprecated.

Either method causes the system contract to emit `CallbackRequest`, which the network picks up to submit the destination transaction. Its three indexed fields are the destination chain, the requesting reactive contract, and the recipient, which makes it cheap for explorers and off-chain infrastructure to filter:

```solidity
event CallbackRequest(
    uint256 indexed chainId,
    address indexed sender,
    address indexed recipient,
    CallbackVersion version,
    bytes configuration
);
```

Writing the contract that receives the callback is covered in [Callback Contracts](/callback-contracts).
