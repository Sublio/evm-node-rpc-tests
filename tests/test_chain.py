import time


def test_chain_id_matches_expected(rpc, expected_chain_id):
    assert int(rpc.call("eth_chainId"), 16) == expected_chain_id


def test_chain_id_and_net_version_agree(rpc):
    # eth_chainId is hex, net_version is a decimal string; they must describe the same chain
    assert int(rpc.call("eth_chainId"), 16) == int(rpc.call("net_version"))


def test_node_is_synced(rpc):
    assert rpc.call("eth_syncing") is False


def test_latest_block_is_fresh(rpc):
    block = rpc.call("eth_getBlockByNumber", "latest", False)
    age = time.time() - int(block["timestamp"], 16)
    assert age < 60, f"Latest block is {age:.0f}s old"


def test_chain_is_progressing(rpc):
    start = int(rpc.call("eth_blockNumber"), 16)
    deadline = time.time() + 40
    while time.time() < deadline:
        if int(rpc.call("eth_blockNumber"), 16) > start:
            return
        time.sleep(3)
    raise AssertionError(f"No new block after block {start} in 40s")
