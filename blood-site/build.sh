#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Fresh runners need to fetch the locked packages before frozen checks.
blood pkg fetch
blood check --all-errors --frozen
blood lint
blood test markdown.blood verify.blood --frozen
mkdir -p target
blood build aballano_site.main --frozen -o target/blood-site-build
./target/blood-site-build
