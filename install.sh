#!/usr/bin/env bash
# Installs or updates keepbusy. Run on the server: sudo bash install.sh
set -euo pipefail
cd "$(dirname "$0")"
install -m 755 keepbusy.py /usr/local/bin/keepbusy.py
install -m 644 keepbusy.service /etc/systemd/system/keepbusy.service
systemctl daemon-reload
systemctl enable keepbusy
systemctl restart keepbusy
systemctl --no-pager status keepbusy | head -5