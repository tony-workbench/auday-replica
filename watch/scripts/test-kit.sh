#!/bin/sh
# Runs AudayKit's tests on the Mac. With only the Command Line Tools installed, swift-testing
# lives outside the default search path, so point the compiler and linker at it.
set -eu
cd "$(dirname "$0")/../AudayKit"
F=/Library/Developer/CommandLineTools/Library/Developer/Frameworks
if xcode-select -p | grep -q CommandLineTools && [ -d "$F/Testing.framework" ]; then
  L=/Library/Developer/CommandLineTools/Library/Developer/usr/lib
  P=/Library/Developer/CommandLineTools/usr/lib/swift/host/plugins/testing
  PLUGIN=""
  if [ -d "$P" ]; then PLUGIN="-Xswiftc -plugin-path -Xswiftc $P"; fi
  # $PLUGIN is left unquoted on purpose so it splits into its four arguments (the path has no spaces).
  # shellcheck disable=SC2086
  exec swift test -Xswiftc -F"$F" $PLUGIN -Xlinker -F"$F" -Xlinker -rpath -Xlinker "$F" -Xlinker -rpath -Xlinker "$L" "$@"
fi
exec swift test "$@"
