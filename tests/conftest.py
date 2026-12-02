import os

import pytest

from noderpc import RpcClient

# Public Sepolia endpoint by default; point RPC_URL at your own node to test it instead.
DEFAULT_RPC_URL = "https://ethereum-sepolia-rpc.publicnode.com"
SEPOLIA_CHAIN_ID = 11155111


@pytest.fixture(scope="session")
def rpc() -> RpcClient:
    return RpcClient(os.environ.get("RPC_URL", DEFAULT_RPC_URL))


@pytest.fixture(scope="session")
def expected_chain_id() -> int:
    return int(os.environ.get("EXPECTED_CHAIN_ID", SEPOLIA_CHAIN_ID))
