#!/usr/bin/env bash
# nixos-config 安装器短链 bootstrap（写一次不再维护）：
#   curl -fsSL https://zhiying-326.github.io/nix | sudo bash
# 永远转发到主仓库 main 的最新 install.sh；INSTALLER_REF/INSTALLER_REPO、
# --dry-run/--config 等环境变量与参数原样透传。
set -o pipefail
curl -fsSL https://raw.githubusercontent.com/zhiying-326/nixos-config/main/install.sh | bash -s -- "$@"
