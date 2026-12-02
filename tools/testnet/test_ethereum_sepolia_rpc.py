"""Strict offline JSON-RPC, URL, receipt, and finality controls."""
from __future__ import annotations

import copy
import hashlib
import json
import unittest

from eth_utils import keccak

from tools.testnet import rpc as r


ADDRESS = "0x" + "11" * 20
OTHER = "0x" + "22" * 20
HASH = "0x" + "ab" * 32
TX_HASH = "0x" + "cd" * 32


def global_resolver(_host):
    return ["93.184.216.34"]


def block(number=100, block_hash=HASH):
    return {
        "number": hex(number),
        "hash": block_hash,
        "timestamp": "0x64",
        "gasLimit": "0x100000",
        "baseFeePerGas": "0x8",
    }


def transaction():
    return {
        "hash": TX_HASH,
        "from": ADDRESS,
        "to": OTHER,
        "nonce": "0x3e8",
        "value": "0x0",
        "input": "0x1234",
        "gas": "0x10000",
        "blockHash": HASH,
        "blockNumber": "0x64",
        "transactionIndex": "0x0",
    }


def receipt():
    return {
        "transactionHash": TX_HASH,
        "transactionIndex": "0x0",
        "from": ADDRESS,
        "to": OTHER,
        "contractAddress": None,
        "status": "0x1",
        "blockHash": HASH,
        "blockNumber": "0x64",
        "gasUsed": "0x100",
        "cumulativeGasUsed": "0x100",
        "effectiveGasPrice": "0x8",
        "logs": [],
        "logsBloom": "0x" + "00" * 256,
    }


class RpcUrlTests(unittest.TestCase):
    def test_only_reviewed_https_endpoint_and_one_trailing_slash(self):
        for value in (r.RPC_URL, r.RPC_URL + "/"):
            self.assertEqual(r.validate_rpc_url(value, expected=r.RPC_URL, resolver=global_resolver), r.RPC_URL)
        rejected = (
            "http://ethereum-sepolia-rpc.publicnode.com",
            "https://user:pass@ethereum-sepolia-rpc.publicnode.com",
            "https://ethereum-sepolia-rpc.publicnode.com:444",
            "https://ethereum-sepolia-rpc.publicnode.com/path",
            "https://ethereum-sepolia-rpc.publicnode.com?token=secret",
            "https://ethereum-sepolia-rpc.publicnode.com/#fragment",
            "https://ethereum-sepolia-rpc.publicnode.com//",
            "https://127.0.0.1",
            "https://localhost",
            " https://ethereum-sepolia-rpc.publicnode.com",
            "https://ethereum-sepolia-rpc.publicnode.com/%2e%2e",
        )
        for value in rejected:
            with self.subTest(value=value):
                with self.assertRaises(r.RpcError) as caught:
                    r.validate_rpc_url(value, expected=r.RPC_URL, source="override", resolver=global_resolver)
                self.assertEqual(str(caught.exception), "RPC_URL_REJECTED:override")
                self.assertNotIn(value, str(caught.exception))

    def test_dns_must_be_global_and_override_must_match_manifest(self):
        with self.assertRaises(r.RpcError):
            r.validate_rpc_url(r.RPC_URL, expected=r.RPC_URL, resolver=lambda _host: ["127.0.0.1"])
        with self.assertRaises(r.RpcError):
            r.validate_rpc_url(r.RPC_URL, expected=r.RPC_URL + "/", resolver=global_resolver)


class JsonRpcTests(unittest.TestCase):
    def test_request_response_identity_and_error_shape(self):
        requests = []

        def transport(request):
            requests.append(request)
            return json.dumps({"jsonrpc": "2.0", "id": request["id"], "result": "0xaa36a7"}).encode()

        client = r.JsonRpcClient(r.RPC_URL, transport=transport, resolver=global_resolver)
        self.assertEqual(client.call("eth_chainId", []), "0xaa36a7")
        self.assertEqual(requests[0]["method"], "eth_chainId")
        self.assertEqual(requests[0]["params"], [])
        for raw in (
            b'{"jsonrpc":"2.0","id":1,"id":2,"result":"0x1"}',
            b'{"jsonrpc":"2.0","id":999,"result":"0x1"}',
            b'{"jsonrpc":"2.0","id":1,"result":"0x1","error":{"code":-1,"message":"x"}}',
            b'{"jsonrpc":"2.0","id":1,"error":{"code":-1,"message":"x"}}',
        ):
            with self.subTest(raw=raw):
                client = r.JsonRpcClient(r.RPC_URL, transport=lambda _request, raw=raw: raw, resolver=global_resolver)
                with self.assertRaises(r.RpcError):
                    client.call("eth_chainId", [])

    def test_chain_block_and_runtime_validation(self):
        client = r.JsonRpcClient(r.RPC_URL, transport=lambda _request: b"{}", resolver=global_resolver)
        self.assertEqual(r.parse_quantity("0x0"), 0)
        self.assertEqual(r.parse_quantity("0xaa36a7"), 11155111)
        for value in ("0x", "0x00", "0X1", "1", 1, True):
            with self.subTest(value=value), self.assertRaises(r.RpcError):
                r.parse_quantity(value)
        validated = r.validate_block(block(), expected_number=100, expected_hash=HASH)
        self.assertEqual(validated["number"], 100)
        with self.assertRaises(r.RpcError):
            r.validate_block(block(), expected_number=101)
        code = b"\x01\x02\x03"
        proof = r.validate_runtime("0x010203", expected_sha256=hashlib.sha256(code).hexdigest(), expected_keccak256="0x" + keccak(code).hex())
        self.assertEqual(proof["runtimeBytes"], 3)
        with self.assertRaises(r.RpcError):
            r.validate_runtime("0x", expected_sha256=hashlib.sha256(code).hexdigest(), expected_keccak256="0x" + keccak(code).hex())

    def test_strict_abi_output_rejects_trailing_and_noncanonical_bytes(self):
        encoded = "0x" + "00" * 31 + "01"
        self.assertEqual(r.decode_abi_strict(["uint256"], encoded), (1,))
        with self.assertRaises(r.RpcError):
            r.decode_abi_strict(["uint256"], encoded + "00")
        with self.assertRaises(r.RpcError):
            r.decode_abi_strict(["bool"], "0x" + "00" * 31 + "02")

    def test_block_hash_pinned_reads_and_transaction_fetch_methods(self):
        requests = []
        results = {
            "eth_getCode": "0x01",
            "eth_getBalance": "0x2",
            "eth_getTransactionCount": "0x3e8",
            "eth_maxPriorityFeePerGas": "0x2",
            "eth_getTransactionByHash": {"hash": TX_HASH},
            "eth_getTransactionReceipt": {"transactionHash": TX_HASH},
        }

        def transport(request):
            requests.append(request)
            return {"jsonrpc": "2.0", "id": request["id"], "result": results[request["method"]]}

        client = r.JsonRpcClient(r.RPC_URL, transport=transport, resolver=global_resolver)
        self.assertEqual(client.code(ADDRESS, HASH), b"\x01")
        self.assertEqual(client.balance(ADDRESS, HASH), 2)
        self.assertEqual(client.transaction_count(ADDRESS, HASH), 1000)
        self.assertEqual(client.max_priority_fee(), 2)
        self.assertEqual(client.transaction(TX_HASH)["hash"], TX_HASH)
        self.assertEqual(client.receipt(TX_HASH)["transactionHash"], TX_HASH)
        self.assertEqual(requests[0]["params"], [ADDRESS, {"blockHash": HASH}])
        self.assertEqual(requests[1]["params"], [ADDRESS, {"blockHash": HASH}])
        self.assertEqual(requests[2]["params"], [ADDRESS, {"blockHash": HASH}])
        self.assertEqual(requests[4]["params"], [TX_HASH])
        self.assertEqual(requests[5]["params"], [TX_HASH])


class ReceiptTests(unittest.TestCase):
    def test_exact_transaction_receipt_and_finality(self):
        tx = transaction()
        rcpt = receipt()
        result = r.validate_receipt(rcpt, tx, expected=tx, gas_limit=65536)
        self.assertEqual(result["status"], 1)
        r.require_finalized(rcpt, finalized_block=block(101, "0x" + "ef" * 32), receipt_block=block())
        r.require_finalized(
            rcpt,
            finalized_block=r.validate_block(block(101, "0x" + "ef" * 32)),
            receipt_block=r.validate_block(block()),
        )
        for label, mutate in (
            ("status", lambda x: x.__setitem__("status", "0x0")),
            ("from", lambda x: x.__setitem__("from", OTHER)),
            ("input", lambda x: x.__setitem__("input", "0x")),
            ("gas", lambda x: x.__setitem__("gasUsed", "0x10001")),
            ("reorg", lambda x: x.__setitem__("blockHash", "0x" + "ef" * 32)),
        ):
            with self.subTest(label=label):
                if label == "input":
                    bad_tx = copy.deepcopy(tx)
                    bad_tx["input"] = "0x"
                    with self.assertRaises(r.RpcError):
                        r.validate_receipt(rcpt, bad_tx, expected=tx, gas_limit=65536)
                else:
                    bad = copy.deepcopy(rcpt)
                    mutate(bad)
                    with self.assertRaises(r.RpcError):
                        r.validate_receipt(bad, tx, expected=tx, gas_limit=65536)
        with self.assertRaises(r.RpcError):
            r.require_finalized(rcpt, finalized_block=block(99, "0x" + "ef" * 32), receipt_block=block())
        with self.assertRaises(r.RpcError):
            r.require_finalized(rcpt, finalized_block=block(101, "0x" + "ef" * 32), receipt_block=block(100, "0x" + "ef" * 32))

    def test_log_identities_and_create_contract_address(self):
        tx = transaction()
        tx["to"] = None
        rcpt = receipt()
        rcpt["to"] = None
        rcpt["contractAddress"] = OTHER
        rcpt["logs"] = [{
            "address": OTHER,
            "topics": [HASH],
            "data": "0x",
            "blockHash": HASH,
            "blockNumber": "0x64",
            "transactionHash": TX_HASH,
            "transactionIndex": "0x0",
            "logIndex": "0x0",
            "removed": False,
        }]
        r.validate_receipt(rcpt, tx, expected={**tx, "contractAddress": OTHER}, gas_limit=65536)
        bad = copy.deepcopy(rcpt)
        bad["logs"][0]["removed"] = True
        with self.assertRaises(r.RpcError):
            r.validate_receipt(bad, tx, expected={**tx, "contractAddress": OTHER}, gas_limit=65536)


if __name__ == "__main__":
    unittest.main()
