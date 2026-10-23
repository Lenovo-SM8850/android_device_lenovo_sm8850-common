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
    expected = '87f54f332136968a44bdb7e43d651e53fec3c1a6a56798af8bb24dd8af9695fd'
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f'{file.dst}: unexpected QTI decoder SHA256 {actual}; expected {expected}')

    # Keep delayed output retries after the QTI decoder timeout.
    offset = 0x1b0a3c
    data[offset:offset + 4] = bytes.fromhex('4b 00 00 14')
    expected = '97823e087e3d34cbf53ca9334e8c5f0002cd265237b9c75600fbe7afa8c6fc97'
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f'{file.dst}: unexpected patched QTI decoder SHA256 {actual}; expected {expected}')
    path.write_bytes(data)
