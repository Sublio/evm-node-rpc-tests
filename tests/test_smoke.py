def test_node_responds_with_block_number(rpc):
    block_number = int(rpc.call("eth_blockNumber"), 16)
    assert block_number > 0
