// swift-tools-version: 5.9
// Microsoft's Objective-C API for ONNX Runtime 1.24.2 (objectivec/, unchanged, MIT, see LICENSE),
// with the runtime itself from Microsoft's NuGet package: run ../scripts/get-onnxruntime.sh first.
import PackageDescription

let package = Package(
    name: "OnnxRuntime",
    platforms: [.iOS(.v15)],
    products: [.library(name: "onnxruntime", type: .static, targets: ["OnnxRuntimeBindings"])],
    targets: [
        .target(name: "OnnxRuntimeBindings", dependencies: ["onnxruntime"], path: "objectivec",
                cxxSettings: [.define("SPM_BUILD")]),
        .binaryTarget(name: "onnxruntime", path: "onnxruntime.xcframework"),
    ],
    cxxLanguageStandard: .cxx17
)
