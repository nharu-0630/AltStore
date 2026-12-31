#!/bin/bash
set -euo pipefail
scheme=$1
mkdir -p out
xcodebuild -version
build() {
    xcodebuild -workspace AltStore.xcworkspace -scheme "$scheme" -configuration Release \
        -derivedDataPath "$RUNNER_TEMP/DerivedData" CODE_SIGNING_ALLOWED=NO RUN_CLANG_STATIC_ANALYZER=NO -quiet "$@" build
}
products="$RUNNER_TEMP/DerivedData/Build/Products"
case "$scheme" in
    AltServer)
        build -destination 'generic/platform=macOS' ARCHS=arm64 ONLY_ACTIVE_ARCH=NO MACOSX_DEPLOYMENT_TARGET=13.0
        app="$products/Release/AltServer.app"
        grep -aFq 'Choose a Signing Team' "$app/Contents/MacOS/AltServer"
        ditto -c -k --keepParent "$app" out/AltServer.zip
        ;;
    AltStore)
        mkdir -p "$RUNNER_TEMP/libs"
        xcrun lipo Dependencies/libcurl/libcurl.a -thin arm64 -output "$RUNNER_TEMP/curl.a"
        xcrun libtool -static -o "$RUNNER_TEMP/libs/libcurl.a" "$RUNNER_TEMP/curl.a"
        build -destination 'generic/platform=iOS' IPHONEOS_DEPLOYMENT_TARGET=17.4 \
            LIBRARY_SEARCH_PATHS="$RUNNER_TEMP/libs \$(inherited)"
        mkdir Payload
        app=Payload/AltStore.app
        ditto "$products/Release-iphoneos/AltStore.app" "$app"
        # AltServer reads the app groups to provision from the signature, so an unsigned app loses its shared data.
        for framework in "$app"/Frameworks/*.framework; do
            codesign --force --sign - "$framework"
        done
        codesign --force --sign - --generate-entitlement-der \
            --entitlements AltWidget/AltWidgetExtension.entitlements "$app/PlugIns/AltWidgetExtension.appex"
        codesign --force --sign - --generate-entitlement-der --entitlements AltStore/AltStore.entitlements "$app"
        codesign --verify --deep --strict "$app"
        ditto -c -k --keepParent Payload out/AltStore.ipa
        ;;
    *) exit 1 ;;
esac
