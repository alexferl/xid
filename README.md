# xid [![test](https://github.com/alexferl/xid/actions/workflows/test.yaml/badge.svg)](https://github.com/alexferl/xid/actions/workflows/test.yaml) [![Coverage Status](https://coveralls.io/repos/github/alexferl/xid/badge.svg?branch=master)](https://coveralls.io/github/alexferl/xid?branch=master)

A Python 3.11+ port of [https://github.com/rs/xid](https://github.com/rs/xid).

## Install

```shell
pip install py-xid
```

## Usage

```python
from xid import XID

guid = XID()

print(guid.string())
# Output: bsqo1inf38q5alkk85a0

print(guid.machine())
# Output: b'\xef\x1a4'

print(guid.pid())
# Output: 21846

print(guid.time())
# Output: 1597341898

print(guid.counter())
# Output: 9716052

print(guid.bytes())
# Output: b'_5\x80\xca\xef\x1a4UV\x94AT'

print(XID("bsqo1inf38q5alkk85a0"))
# Output: XID('bsqo1inf38q5alkk85a0')

print(XID(b"_5\x80\xca\xef\x1a4UV\x94AT"))
# Output: XID('bsqo1inf38q5alkk85a0')
```

`XID` raises `InvalidXID` when given an encoded string or raw bytes with the wrong length or invalid characters.

```python
from xid import InvalidXID, XID

try:
    XID("invalid")
except InvalidXID:
    print("not a valid xid")
```
