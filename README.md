# evm-node-rpc-tests

[![Node RPC Tests](https://github.com/Sublio/evm-node-rpc-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/Sublio/evm-node-rpc-tests/actions/workflows/tests.yml)

A small pytest framework for testing the JSON-RPC interface of a single EVM node. By default it runs against a public **Sepolia** endpoint, and you can point it at any node, including your own, with an environment variable.

It's the kind of check you run before and after a node upgrade, or on a schedule against a live node: is it on the right chain, synced, producing fresh blocks, and answering in the shape clients expect?

## Structure

```
src/noderpc/client.py   RpcClient + RpcError: a thin JSON-RPC 2.0 client
tests/conftest.py       session fixtures: rpc client, expected chain ID (from env)
tests/test_smoke.py     the node answers at all
tests/test_chain.py     right chain, synced, fresh and progressing blocks
tests/test_errors_and_schema.py   error codes, null semantics, block schema, chain linkage
```

### The client

`RpcClient.call(method, *params)` sends one JSON-RPC 2.0 request and checks the response envelope before returning `result`:

- **Two kinds of failure are kept apart.** HTTP-level failures raise from `raise_for_status()`. JSON-RPC errors come back with HTTP **200** and an `error` object, and they raise `RpcError` with the numeric `code`, so tests can assert on exact codes.
- **The response `id` must match the request `id`**, so a mismatched response behind a load balancer fails loudly.
- A `requests.Session` keeps the connection alive across calls.

## What's tested and why

| Test | Catches |
|---|---|
| `eth_chainId` equals the expected chain | Connected to the wrong network |
| `eth_chainId` (hex) agrees with `net_version` (decimal) | A node or config reporting inconsistent chain identity |
| `eth_syncing` is `false` | A node still catching up and serving stale state |
| Latest block is under 60 s old | A node that answers but is stuck on an old head |
| Block number grows within 40 s | Block production or import has stalled (Sepolia makes a block about every 12 s) |
| Unknown method → `-32601` | Wrong error codes break wallets and SDKs that branch on them |
| Malformed address → `-32602` | Invalid input reported as the wrong error |
| A future block → `null` | Clients rely on `null` to mean "not there yet" |
| Latest block schema | Missing fields or wrong formats (hash = 32 bytes hex, `gasUsed <= gasLimit`) |
| `parentHash` equals the previous block's `hash` | Inconsistent chain data, for example from mixed backends |

The expected error codes and the `null` behaviour were verified against the live endpoint, not assumed.

## Run

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv run pytest                                   # public Sepolia endpoint
RPC_URL=http://localhost:8545 uv run pytest     # your own node
RPC_URL=<mainnet-url> EXPECTED_CHAIN_ID=1 uv run pytest
```

| Variable | Default |
|---|---|
| `RPC_URL` | `https://ethereum-sepolia-rpc.publicnode.com` |
| `EXPECTED_CHAIN_ID` | `11155111` (Sepolia) |

## CI

GitHub Actions runs `ruff check`, `ruff format --check` and pytest on every push and PR, and **daily on a schedule**: a live node can break with no code change, so the suite doubles as a lightweight health monitor. A JUnit XML report is uploaded as an artifact.

## Limits and next steps

- The default endpoint is a public, load-balanced service rather than one machine, so freshness and linkage checks also reflect its backend pool. Set `RPC_URL` to test a single node.
- Next: transaction-level checks (`eth_getTransactionReceipt` for a known tx, `eth_estimateGas` and `eth_call` against a known contract), batch requests, latency budgets, and `eth_getLogs` range limits.
