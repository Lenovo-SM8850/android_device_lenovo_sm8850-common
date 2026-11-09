#
# SPDX-License-Identifier: Apache-2.0
#

import hashlib
from pathlib import Path

from extract_utils.fixups_blob import (
    BlobFixupCtx,
    File,
)


def blob_fixup(
    ctx: BlobFixupCtx,
    file: File,
    file_path: str,
    *args,
    **kwargs,
):
    path = Path(file_path)
    data = bytearray(path.read_bytes())
    expected = 'e24302326bb6379199b014f3142ef259ce5b83d05cb218980430967938a349b6'
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'{file.dst}: unexpected hexlp session source')
    pattern = bytes.fromhex('1f 05 1b 71')
    if data.count(pattern) != 1:
        raise ValueError(f'{file.dst}: expected one resolution cap, found {data.count(pattern)}')
    offset = data.index(pattern)
    data[offset:offset + 4] = bytes.fromhex('1f c5 1d 71')
    fixed = '498198bbd436d52b7147516f39c15ab233370cee2371f83ed95b310c0b2e834b'
    if hashlib.sha256(data).hexdigest() != fixed:
        raise ValueError(f'{file.dst}: unexpected patched hexlp session')
    path.write_bytes(data)
