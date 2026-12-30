#!/usr/bin/env bash
set -eu
# 假数据，随机生成，和任何真人无关
python3 "$(dirname "$0")/../../scripts/sample_chat.py" .
