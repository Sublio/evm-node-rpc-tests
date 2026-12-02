import re

import pytest

from noderpc import RpcError

HEX = re.compile(r"^0x[0-9a-f]*$")
HASH = re.compile(r"^0x[0-9a-f]{64}$")


def test_unknown_method_returns_method_not_found(rpc):
    with pytest.raises(RpcError) as err:
        rpc.call("eth_doesNotExist")
    assert err.value.code == -32601


def test_invalid_address_returns_invalid_params(rpc):
    with pytest.raises(RpcError) as err:
        rpc.call("eth_getBalance", "0x123", "latest")
    assert err.value.code == -32602


def test_future_block_returns_null(rpc):
    latest = int(rpc.call("eth_blockNumber"), 16)
    assert rpc.call("eth_getBlockByNumber", hex(latest + 1_000_000), False) is None


def test_latest_block_schema(rpc):
    block = rpc.call("eth_getBlockByNumber", "latest", False)
    for field in (
        "number",
        "hash",
        "parentHash",
        "timestamp",
        "gasUsed",
        "gasLimit",
        "baseFeePerGas",
    ):
        assert field in block, f"Missing field: {field}"
    assert HASH.match(block["hash"])
    assert HASH.match(block["parentHash"])
    assert HEX.match(block["number"])
    assert int(block["gasUsed"], 16) <= int(block["gasLimit"], 16)


def test_parent_hash_links_to_previous_block(rpc):
    latest = rpc.call("eth_getBlockByNumber", "latest", False)
    parent = rpc.call("eth_getBlockByNumber", hex(int(latest["number"], 16) - 1), False)
    assert latest["parentHash"] == parent["hash"]
