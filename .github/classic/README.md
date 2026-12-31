# AltStore Classic with team selection

[Latest unsigned downloads](https://github.com/nharu-0630/AltStore/releases/latest) · [Workflow](https://github.com/nharu-0630/AltStore/actions/workflows/classic.yml)

AltServer prompts before registering a device when an account belongs to multiple teams. Select the existing signing team to update an app in place. Use the patched AltStore IPA for refreshes that prefer the installed provisioning profile's team. AltServer's default download still comes from the official feed.

## Rebuild a release

Download the patch, build script and checksums from the release. Use the full Classic SHA linked in its notes. On macOS with Xcode 26.3, run these commands from the download directory.

```sh
git clone https://github.com/altstoreio/AltStore.git source
cd source
git checkout --detach "$CLASSIC_SHA"
git submodule update --init --recursive
git apply --check ../team-picker.patch
git apply ../team-picker.patch
export RUNNER_TEMP="$(mktemp -d)"
bash ../build.sh AltServer
bash ../build.sh AltStore
```

The packages are in `source/out`. They have no signing identity, but the IPA is ad hoc signed so that it keeps its app group entitlement. Without it, AltStore fails to launch and loses its list of installed apps. Verify downloaded release files with `shasum -a 256 -c SHA256SUMS` in the directory containing all five assets.

## Maintain the patch

The workflow checks upstream daily at 19:23 UTC. Each release identifies the Classic commit and the fork commit. The fork tag contains the automation. Use the linked Classic commit and patch to reproduce the app source.

If a hunk fails, review the affected code against the new Classic commit. In a clean checkout of that commit with the intended changes, regenerate the patch with `git diff --binary HEAD -- AltServer/Devices/ALTDeviceManager+Installation.swift AltStore/Operations/AuthenticationOperation.swift AltStore.xcodeproj/project.pbxproj`. Replace `.github/classic/team-picker.patch` on the fork's marketplace branch. Check the picker and refresh behavior before publishing changes. A clean patch application alone cannot detect behavioral changes upstream.
