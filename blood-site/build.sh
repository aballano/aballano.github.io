#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
blood pkg fetch --frozen
python3 prepare.py
blood check --all-errors --frozen
blood lint
blood build aballano_site.main --frozen -o target/blood-site-build
./target/blood-site-build
python3 verify.py
