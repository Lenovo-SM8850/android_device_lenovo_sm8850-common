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
    cases = {'87f54f332136968a44bdb7e43d651e53fec3c1a6a56798af8bb24dd8af9695fd': (1772092, '69090054', '97823e087e3d34cbf53ca9334e8c5f0002cd265237b9c75600fbe7afa8c6fc97'), '8b95c98941fe03657c6d0c41d9892f380603a25a6642017fdc7e5703cadef3e8': (1780816, '69090054', 'e778f61c4ea31af061ea6b986dfe2f94cd0b46971a2230fda2db2b599cb145a3')}
    actual = hashlib.sha256(data).hexdigest()
    if actual not in cases:
        raise ValueError(f"{file.dst}: unexpected QTI decoder SHA256 {actual}")
    offset, original, expected = cases[actual]
    if data[offset:offset + 4] != bytes.fromhex(original):
        raise ValueError("Unexpected output-allocation retry branch")
    # DecoderOutputAllocator::handleOutputBufferAllocation: keep retries.
    data[offset:offset + 4] = bytes.fromhex("4b 00 00 14")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Unexpected patched QTI decoder SHA256")
    path.write_bytes(data)
