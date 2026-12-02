import itertools

import requests


class RpcError(Exception):
    """JSON-RPC error returned by the node (the HTTP call itself succeeded)."""

    def __init__(self, code: int, message: str):
        super().__init__(f"RPC error {code}: {message}")
        self.code = code
        self.message = message


class RpcClient:
    def __init__(self, url: str, timeout: float = 10.0):
        self.url = url
        self.timeout = timeout
        self.session = requests.Session()
        self._ids = itertools.count(1)

    def call(self, method: str, *params):
        payload = {
            "jsonrpc": "2.0",
            "id": next(self._ids),
            "method": method,
            "params": list(params),
        }
        response = self.session.post(self.url, json=payload, timeout=self.timeout)
        response.raise_for_status()
        body = response.json()

        assert body.get("jsonrpc") == "2.0", f"Bad envelope: {body}"
        assert body.get("id") == payload["id"], f"Response id mismatch: {body}"

        if "error" in body:
            raise RpcError(body["error"]["code"], body["error"]["message"])
        return body["result"]
