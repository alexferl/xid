import hashlib
import operator
import threading
import unittest
from typing import Any, cast
from unittest import mock

from xid import XID, InvalidXID
from xid import xid as xid_module

KNOWN_VECTORS: list[tuple[bytes, int, bytes, int, int]] = [
    (
        bytes([0x4D, 0x88, 0xE1, 0x5B, 0x60, 0xF4, 0x86, 0xE4, 0x28, 0x41, 0x2D, 0xC9]),
        1300816219,
        b"`\xf4\x86",
        0xE428,
        4271561,
    ),
    (
        bytes([0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]),
        0,
        b"\x00\x00\x00",
        0x0000,
        0,
    ),
    (
        bytes([0x00, 0x00, 0x00, 0x00, 0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0x00, 0x00, 0x01]),
        0,
        b"\xaa\xbb\xcc",
        0xDDEE,
        1,
    ),
]

KNOWN_RAW = KNOWN_VECTORS[0][0]
KNOWN_STRING = "9m4e2mr0ui3e8a215n4g"


class TestXID(unittest.TestCase):
    def test_parts_extraction(self) -> None:
        for raw, ts, machine, pid, counter in KNOWN_VECTORS:
            with self.subTest(raw=raw):
                xid = XID(raw)
                self.assertEqual(ts, xid.time())
                self.assertEqual(machine, xid.machine())
                self.assertEqual(pid, xid.pid())
                self.assertEqual(counter, xid.counter())
                self.assertEqual(raw, xid.bytes())

    def test_new(self) -> None:
        xids = [XID() for _ in range(100)]

        self.assertEqual(len(xids), len(set(xids)))
        self.assertEqual({xids[0].machine()}, {xid.machine() for xid in xids})
        self.assertEqual({xids[0].pid()}, {xid.pid() for xid in xids})

    def test_counter_increments(self) -> None:
        first = XID()
        second = XID()

        self.assertEqual((first.counter() + 1) & 0xFFFFFF, second.counter())

    def test_string(self) -> None:
        self.assertEqual(KNOWN_STRING, XID(KNOWN_RAW).string())

    def test_encode_from_string(self) -> None:
        xid = XID(KNOWN_STRING)

        self.assertEqual(KNOWN_STRING.encode("utf-8"), xid.encode())
        self.assertEqual(KNOWN_RAW, xid.bytes())
        self.assertEqual(KNOWN_STRING, str(xid))

    def test_decode_invalid_length(self) -> None:
        for value in ("invalid", "a" * 21):
            with self.subTest(value=value), self.assertRaises(InvalidXID):
                XID(value)

    def test_decode_invalid_characters(self) -> None:
        for value in ("z" * 20, "Z" * 20, "9m4e2mr0ui3e8a215n4!"):
            with self.subTest(value=value), self.assertRaises(InvalidXID):
                XID(value)

    def test_encode_from_bytes_invalid_length(self) -> None:
        for value in (b"\xff", bytes(13)):
            with self.subTest(value=value), self.assertRaises(InvalidXID):
                XID(value)

    def test_from_bytes_invariant(self) -> None:
        xid1 = XID(KNOWN_RAW)
        xid2 = XID(xid1.bytes())

        self.assertEqual(xid1, xid2)

    def test_repr(self) -> None:
        self.assertEqual(f"XID('{KNOWN_STRING}')", repr(XID(KNOWN_RAW)))

    def test_pass_timestamp(self) -> None:
        self.assertEqual(1234567890, XID(t=1234567890).time())

    def test_pass_zero_timestamp(self) -> None:
        self.assertEqual(0, XID(t=0).time())

    def test_pass_wrong_type(self) -> None:
        values: tuple[object, ...] = ([], 123)
        for value in values:
            with self.subTest(value=value), self.assertRaises(TypeError):
                XID(id_=cast(Any, value))

    def test_compare(self) -> None:
        xid1 = XID(KNOWN_VECTORS[1][0])
        xid2 = XID(KNOWN_VECTORS[2][0])

        self.assertFalse(xid1 == xid2)
        self.assertTrue(xid1 != xid2)
        self.assertLess(xid1, xid2)
        self.assertLessEqual(xid1, xid2)
        self.assertGreater(xid2, xid1)
        self.assertGreaterEqual(xid2, xid1)

    def test_compare_non_xid(self) -> None:
        xid = XID(KNOWN_RAW)
        other = cast(Any, KNOWN_STRING)

        self.assertFalse(xid == other)
        self.assertTrue(xid != other)
        for comparison in (operator.lt, operator.le, operator.gt, operator.ge):
            with self.subTest(comparison=comparison.__name__), self.assertRaises(TypeError):
                comparison(xid, other)

    def test_hash(self) -> None:
        xid1 = XID(KNOWN_RAW)
        xid2 = XID(KNOWN_RAW)

        self.assertEqual(hash(xid1), hash(xid2))
        self.assertEqual(1, len({xid1, xid2}))

    def test_invalid_xid_message(self) -> None:
        default = InvalidXID()
        custom = InvalidXID("custom")

        self.assertEqual("Invalid ID", default.message)
        self.assertEqual("Invalid ID", str(default))
        self.assertEqual("custom", custom.message)
        self.assertEqual("custom", str(custom))

    def test_rand_int(self) -> None:
        with mock.patch("xid.xid.os.urandom", return_value=b"\x01\x02\x03"):
            self.assertEqual(0x010203, xid_module.rand_int())

    def test_read_machine_id(self) -> None:
        hostname = "example.com"
        expected = hashlib.md5(hostname.encode("utf-8"), usedforsecurity=False).digest()[:3]

        with mock.patch("xid.xid.platform.node", return_value=hostname):
            self.assertEqual(expected, xid_module.read_machine_id())

    def test_read_machine_id_fallback(self) -> None:
        with (
            mock.patch("xid.xid.platform.node", side_effect=OSError("no hostname")),
            mock.patch("xid.xid.os.urandom", return_value=b"\x01\x02\x03"),
            self.assertLogs("xid", level="WARNING") as logs,
        ):
            self.assertEqual(b"\x01\x02\x03", xid_module.read_machine_id())

        self.assertIn("no hostname", logs.output[0])

    def test_uint8(self) -> None:
        self.assertEqual(0, xid_module._uint8(0))
        self.assertEqual(255, xid_module._uint8(255))
        self.assertEqual(0, xid_module._uint8(256))
        self.assertEqual(255, xid_module._uint8(-1))

    def test_thread_safety(self) -> None:
        xids: list[XID] = []
        lock = threading.Lock()

        def generate() -> None:
            local = [XID() for _ in range(50)]
            with lock:
                xids.extend(local)

        threads = [threading.Thread(target=generate) for _ in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        self.assertEqual(400, len(xids))
        self.assertEqual(400, len({xid.string() for xid in xids}))
