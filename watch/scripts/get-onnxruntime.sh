#!/bin/sh
# Downloads ONNX Runtime 1.24.2 for iOS (about 120 MB) from Microsoft's NuGet package, checks it,
# and puts onnxruntime.xcframework in watch/OnnxRuntime, where the Xcode project expects it.
# Usage: scripts/get-onnxruntime.sh
set -eu
VERSION=1.24.2
SHA256=782564d3d68e87269ea1812cc94710ad06fe014faf093f01a6f89d0bd58719d3
TARGET="$(cd "$(dirname "$0")/../OnnxRuntime" && pwd)/onnxruntime.xcframework"
if [ -d "$TARGET" ]; then
  echo "Already there: $TARGET"
  exit 0
fi
DIR=$(mktemp -d)
trap 'rm -rf "$DIR"' EXIT
curl -fL --retry 3 --max-time 900 -o "$DIR/package.zip" \
  "https://api.nuget.org/v3-flatcontainer/microsoft.ml.onnxruntime/$VERSION/microsoft.ml.onnxruntime.$VERSION.nupkg"
echo "$SHA256  $DIR/package.zip" | shasum -a 256 -c - >/dev/null || { echo "The download does not match its checksum; nothing was installed." >&2; exit 1; }
unzip -q "$DIR/package.zip" runtimes/ios/native/onnxruntime.xcframework.zip -d "$DIR"
unzip -q "$DIR/runtimes/ios/native/onnxruntime.xcframework.zip" -d "$DIR/out"
mv "$(find "$DIR/out" -name onnxruntime.xcframework -type d | head -1)" "$TARGET"
echo "Installed: $TARGET"
