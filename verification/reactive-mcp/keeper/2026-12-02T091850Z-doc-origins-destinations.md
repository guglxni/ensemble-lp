---
capturedAt: 2026-12-02T09:18:50Z
transport: native Hermes MCP tool_call
tool: mcp__reactive_mcp__get_doc
arguments: {slug: origins-and-destinations}
sourcePin: Reactive-Network/reactive-docs@a7904f2
---

**OK_DOCS** (proven) — Origins & Destinations (https://dev.reactive.network/origins-and-destinations).

# Origins & Destinations

Source: https://dev.reactive.network/origins-and-destinations

## Overview

Reactive contracts can listen to event logs on one chain and trigger actions on another. To describe that flow, we use two roles:

- **Origin:** the chain where events happen and event logs are read from (the event source).
- **Destination:** the chain where Reactive Network delivers a callback transaction (the chain where state changes occur).

Origins and destinations don’t have to be the same. A single reactive contract can subscribe to events from multiple origin chains, and it can send callbacks to one or more destination chains. Your Solidity logic can also choose the destination conditionally.

## Callback Proxy Address

Callbacks are delivered by Reactive Signer, which posts transactions to destination chains. These transactions pass through a callback proxy contract, which makes them verifiable and safe for destination-side contracts.

A destination contract can validate a callback by checking that `msg.sender` is the relevant callback proxy and the original sender from Reactive Network is Reactive Signer.

## Testnet Chains

> **Note**
>
> **Origin/Destination**
>
> Origin is the chain where events originate (and are read from). Destination is the chain where callbacks are delivered in response to those events. Mainnets and testnets must not be mixed: if the origin is a testnet, the destination must also be a testnet.

| Chain | Origin / Destination | Chain ID | Callback Proxy | RPC |
|---|---|---|---|---|
| Base Sepolia | origin and destination | 84532 | `0x476F44b11F5C942c58f4c8E3d0300E5710743585` | [Chainlist](https://chainlist.org/chain/84532) |
| Ethereum Sepolia | origin and destination | 11155111 | `0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4` | [Chainlist](https://chainlist.org/chain/11155111) |
| Reactive Lasna | origin and destination | 5318007 | `0x8888888888888888888888888888888888888888` | `https://lasna-rpc.rnk.dev/` |
| Unichain Sepolia | origin and destination | 1301 | `0x775c9B990ADe401060B78D0e98684eEf8d2466C1` | [Chainlist](https://chainlist.org/chain/1301) |

The omitted mainnet table was present in the tool output but is not load-bearing for this testnet-only design; the full live page capture is retained at `research/reactive-keeper/sources/reactive-origins-destinations.txt`.
