/*
 * SPDX-License-Identifier: Apache-2.0
 */

#include <android-base/properties.h>

#include <string>

namespace android {
namespace init {
uint32_t InitPropertySet(const std::string& name, const std::string& value);
}  // namespace init
}  // namespace android

using android::base::GetProperty;
using android::init::InitPropertySet;

namespace {
void OverrideProperty(const std::string& name, const std::string& value) {
    // Recovery may not have the partition properties.
    if (!GetProperty(name, "").empty()) {
        InitPropertySet(name, value);
    }
}
}  // anonymous namespace

void vendor_load_properties() {
    const std::string name = GetProperty("ro.product.name", "");
    if (!name.empty()) {
        for (const auto* partition : {"odm", "product", "system", "system_ext", "vendor"}) {
            OverrideProperty(std::string("ro.product.") + partition + ".name", name);
        }
    }

    // The blobs are from Android 16.
    for (const auto* partition : {"odm", "system_dlkm", "vendor", "vendor_dlkm"}) {
        const std::string version = std::string("ro.") + partition + ".build.version.";
        OverrideProperty(version + "release", "16");
        OverrideProperty(version + "release_or_codename", "16");
        OverrideProperty(version + "sdk", "36");
    }
    OverrideProperty("ro.board.api_level", "202504");

    // The product partition can't override its own property in build.prop.
    const std::string incremental = GetProperty("ro.system.build.version.incremental", "");
    if (!incremental.empty()) {
        OverrideProperty("ro.product.build.version.incremental", incremental);
    }
}
