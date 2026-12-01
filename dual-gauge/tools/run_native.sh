#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
test_dir=$(mktemp -d "${TMPDIR:-/tmp}/dual-gauge-native.XXXXXX")
trap 'rm -rf "$test_dir"' EXIT HUP INT TERM
c++ -std=c++17 -O2 -I test/fakes -I include -I ../shared/IndexedFramebuffer/src \
    test/display_test.cpp src/gauges/Display.cpp ../shared/IndexedFramebuffer/src/IndexedFramebuffer.cpp -o "$test_dir/display"
c++ -std=c++17 -O2 -I include -I ../shared/GaugeMath/src test/compass_math_test.cpp -o "$test_dir/compass"
c++ -std=c++17 -O2 -I include -I ../shared/GaugeMath/src test/horizon_geometry_test.cpp -o "$test_dir/horizon"
"$test_dir/display"
"$test_dir/compass"
"$test_dir/horizon"
