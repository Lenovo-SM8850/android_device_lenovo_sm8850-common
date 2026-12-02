#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

COMMON_PATH := device/lenovo/sm8850-common

# Architecture
TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-2a-dotprod
TARGET_CPU_ABI := arm64-v8a
TARGET_CPU_VARIANT := generic
TARGET_CPU_VARIANT_RUNTIME := oryon

# Assert
TARGET_BOARD_INFO_FILE := $(COMMON_PATH)/board-info.txt

# Bootloader
TARGET_BOOTLOADER_BOARD_NAME := canoe

# Platform
TARGET_BOARD_PLATFORM := canoe
BOARD_USES_QCOM_HARDWARE := true
