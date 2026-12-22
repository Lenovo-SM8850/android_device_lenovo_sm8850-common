#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from pathlib import Path
import re
import xml.etree.ElementTree as ET

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/lenovo/sm8850-common',
    'hardware/lenovo',
    'hardware/qcom-caf/sm8850',
    'hardware/qcom-caf/wlan',
    'vendor/qcom/opensource/commonsys/display',
    'vendor/qcom/opensource/commonsys-intf/display',
    'vendor/qcom/opensource/dataservices',
]


def lib_fixup_system_suffix(lib: str, partition: str) -> str:
    return f'{lib}-system' if partition == 'system_ext' else lib


def lib_fixup_framework_suffix(lib: str, partition: str) -> str:
    return f'{lib}-system' if partition in ('system', 'system_ext') else lib


lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    'vendor.qti.hardware.perf2-V1-ndk':
        lib_fixup_framework_suffix,
    'vendor.qti.hardware.cacertaidlservice-V1-ndk':
        lib_fixup_system_suffix,
    'vendor.qti.ImsRtpService-V2-ndk':
        lib_fixup_system_suffix,
    'vendor.qti.diaghal-V1-ndk':
        lib_fixup_framework_suffix,
    'vendor.qti.diaghal@1.0':
        lib_fixup_system_suffix,
    'vendor.qti.imsrtpservice@3.0':
        lib_fixup_system_suffix,
    'vendor.qti.imsrtpservice@3.1':
        lib_fixup_system_suffix,
    'libdolbyui':
        lambda lib, partition: f'{lib}-system' if partition == 'system' else lib,
    'libdolbyproxyandroid':
        lambda lib, partition: f'{lib}-system' if partition == 'system' else lib,
    'vendor.qti.hardware.wifidisplaysession_aidl-V1-ndk':
        lib_fixup_system_suffix,
    'vendor.qti.qccsyshal_aidl-V1-ndk':
        lib_fixup_system_suffix,
}


def enable_expensive_rendering(ctx, file, file_path, **kwargs):
    path = Path(file_path)
    data = path.read_bytes()
    end = b'    </PerfBoost>'
    sections = ET.fromstring(data).findall('PerfBoost')
    if len(sections) != 1 or data.count(end) != 1:
        raise ValueError(f'{file.dst}: expected one PerfBoost section')
    if any(int(config.get('Id', '0'), 0) == 0x10A5 for config in sections[0].findall('Config')):
        raise ValueError(f'{file.dst}: 0x10A5 is already defined')

    newline = b'\r\n' if b'\r\n' in data else b'\n'
    hint = newline.join((
        b'',
        b'        <!-- Expensive Rendering -->',
        b'        <!-- GPU - min clock 342 MHz -->',
        b'        <Config',
        b'            Id="0x000010A5" Enable="true" Timeout="0" Target="canoe"',
        b'            Resources="0x42830000, 342" />',
        end,
    ))
    path.write_bytes(data.replace(end, hint))


def enable_ull_scan_requests(ctx, file, file_path, **kwargs):
    path = Path(file_path)
    data = path.read_bytes()
    lines = data.splitlines(keepends=True)
    ends = [i for i, line in enumerate(lines) if line.rstrip(b'\r\n') == b'END']
    if len(ends) != 1 or re.search(rb'(?m)^\s*wlm_latency_flags_ultralow\s*=', data):
        raise ValueError(f'{file.dst}: expected one END and no ULL latency assignment')

    newline = b'\r\n' if lines[ends[0]].endswith(b'\r\n') else b'\n'
    lines.insert(ends[0], b'wlm_latency_flags_ultralow=0x180c82' + newline)
    path.write_bytes(b''.join(lines))


blob_fixups: blob_fixups_user_type = {
    'system_ext/priv-app/WfdService/WfdService.apk': blob_fixup()
        .apktool_patch('blob-patches/WfdService.patch'),
    'system_ext/etc/permissions/telephony_system-ext_privapp-permissions-qti.xml': blob_fixup()
        .regex_replace('<privapp-permissions package="(?:org.codeaurora.dialer|com.android.mms)">[\\s\\S]*?</privapp-permissions>', ''),
    (
        'system/lib64/libdolbyui.so',
        'vendor/lib64/libdolbyui.so',
    ): blob_fixup()
        .replace_needed('android.hardware.graphics.common-V6-ndk.so', 'android.hardware.graphics.common-V7-ndk.so'),
    (
        'vendor/lib64/c2.dolby.vision.dec.so',
        'vendor/lib64/c2.dolby.vision.sec.dec.so',
    ): blob_fixup()
        .add_needed('libcodec2_shim.so'),
    'system_ext/lib64/libwfdservice.so': blob_fixup()
        .replace_needed('android.media.audio.common.types-V4-cpp.so', 'android.media.audio.common.types-V5-cpp.so'),
    'vendor/etc/seccomp_policy/qsap_qapeservice.policy': blob_fixup()
        .add_line_if_missing('lseek: 1'),
    (
        'vendor/bin/poweropt-service',
        'vendor/bin/qsap_mpamsvc',
        'vendor/lib64/camera/components/com.qti.node.fd.so',
        'vendor/lib64/hw/camera.qcom.core.so',
        'vendor/lib64/libcamerapoweroptfeature.so',
        'vendor/lib64/libgamepoweroptfeature.so',
        'vendor/lib64/liboffscreenpoweroptfeature.so',
        'vendor/lib64/libpowercore.so',
        'vendor/lib64/libpsmoptfeature.so',
        'vendor/lib64/libvideooptfeature.so',
        'vendor/lib64/soundfx/libquasar.so',
    ): blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v36.so'),
    'vendor/lib64/libaudioserviceexampleimpl.so': blob_fixup()
        .add_needed('libaudioutils_shim.so')
        .add_needed('libbluetooth_audio_session_aidl_shim.so'),
    'vendor/lib64/vendor.qti.hardware.camera.offlinecamera-service-impl.so': blob_fixup()
        .replace_needed('android.hardware.graphics.allocator-V1-ndk.so', 'android.hardware.graphics.allocator-V2-ndk.so'),
    'vendor/lib64/libqcodec2_core.so': blob_fixup()
        .replace_needed('android.hardware.graphics.common-V5-ndk.so', 'android.hardware.graphics.common-V7-ndk.so'),
    'vendor/lib64/libqcodec2_v4l2codec.so': blob_fixup()
        .patch_file('blob-patches/libqcodec2_v4l2codec.py'),
    'vendor/etc/vintf/manifest/qms-saidl.xml': blob_fixup()
        .regex_replace(r'\s*<hal format="aidl">\s*<name>vendor\.qti\.data\.dmapconsent</name>\s*<version>2</version>\s*<fqname>IService/default</fqname>\s*</hal>', ''),
    'vendor/etc/init/vendor.dolby.media.c2-service-vision.rc': blob_fixup()
        .regex_replace('( +)class hal\\n', '\\g<0>\\1onrestart restart dvs-aidl-service\\n'),
    'vendor/etc/perf/perfboostsconfig.xml': blob_fixup()
        .call(enable_expensive_rendering, need_tmp_dir=False),
    'vendor/etc/seccomp_policy/syshealthmon.policy': blob_fixup()
        .add_line_if_missing('clock_gettime: 1')
        .add_line_if_missing('lseek: 1'),
    'vendor/lib64/hw/vendor.qti.hardware.fm-impl.so': blob_fixup()
        .remove_needed('libqmi.so'),
    'vendor/lib64/libcamxdumpinforecorder.so': blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v36.so'),
    'vendor/etc/sensors/config/json.lst': blob_fixup()
        .regex_replace(r'(?m)^molokai_[a-z0-9_]+\.json(?:\r?\n|$)', '')
        .regex_replace(
            r'(?m)^(?:alana_(?:fcal_mmc56x3x|tmd3765)_0|kaanapali_(?:default_sensors|'
            r'fcal_mmc56x3x_0|hdk_(?:bu52053nvx|mmc56x3x|sx932x|tmd3765)_0|'
            r'(?:hdk|mtp|vertigo)_lsm6dsv_[01]|lsm6dsv_1|(?:mtp|vertigo)_mmc56x3x_0|'
            r'sht4x_0|tmd3765_0)|qsh_camera_(?:(?:common|ov32c4c_4)_sm8845|'
            r'imx688_6(?:_actuator)?))\.json(?:\r?\n|$)', ''
        ),
    'vendor/etc/wifi/peach_v2/WCNSS_qcom_cfg.ini': blob_fixup()
        .call(enable_ull_scan_requests, need_tmp_dir=False),
    'vendor/lib64/camera/components/com.qti.node.dewarp.so': blob_fixup()
        .replace_needed('android.hardware.graphics.allocator-V1-ndk.so', 'android.hardware.graphics.allocator-V2-ndk.so'),
    'vendor/lib64/soundfx/libswgamedapaidl.so': blob_fixup()
        .replace_needed('android.hardware.audio.effect-V3-ndk.so', 'android.hardware.audio.effect-V4-ndk.so')
        .replace_needed('android.media.audio.common.types-V4-ndk.so', 'android.media.audio.common.types-V5-ndk.so'),
}  # fmt: skip


def write_face_manifest(ctx, packages_ctx):
    ctx.bp_out.write('\nprebuilt_etc {\n    name: "face-lenovo.xml",\n    src: "proprietary/vendor/etc/vintf/manifest/face-default.xml",\n    filename: "face-default.xml",\n    relative_install_path: "vintf/manifest",\n    vendor: true,\n}\n')
    ctx.product_mk_out.write('\nPRODUCT_PACKAGES += face-lenovo.xml\n')

module = ExtractUtilsModule(
    'sm8850-common',
    'lenovo',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)


for proprietary_file in module.proprietary_files:
    proprietary_file.add_post_makefile_generation_fn(write_face_manifest)


module.add_proprietary_file('proprietary-files-phone.txt').add_copy_files_guard(
    'TARGET_IS_TABLET', 'true', invert=True
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
