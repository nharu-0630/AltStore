import plistlib
from zipfile import ZipFile

APP_GROUP = "group.com.rileytestut.AltStore"
ENTITLEMENTS_MAGIC = bytes.fromhex("fade7171")


def entitlements(binary):
    # The signature is at the end of the binary: magic, big-endian blob length, then the XML plist.
    start = binary.rfind(ENTITLEMENTS_MAGIC)
    if start < 0:
        return {}
    length = int.from_bytes(binary[start + 4:start + 8], "big")
    return plistlib.loads(binary[start + 8:start + length])


def verify_app_group(path, executables):
    with ZipFile(path) as archive:
        for executable in executables:
            groups = entitlements(archive.read(executable)).get("com.apple.security.application-groups", [])
            if APP_GROUP not in groups:
                raise ValueError(f"App group entitlement missing from {executable} in {path}")


def verify(path, root, executable):
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError(f"Corrupt archive: {path}")
        if any(name.lower().endswith((".mobileprovision", ".provisionprofile", ".p12", ".p8", ".key"))
               for name in archive.namelist()):
            raise ValueError(f"Unexpected signing material in {path}")
        info = plistlib.loads(archive.read(root + "Info.plist"))
        name = info["CFBundleExecutable"]
        binary = archive.read(root + executable)
        if name != executable.split("/")[-1] or binary[:8] != bytes.fromhex("cffaedfe0c000001"):
            raise ValueError(f"Expected an arm64 executable in {path}")
        if name == "AltServer" and b"Choose a Signing Team" not in binary:
            raise ValueError("Signing team picker missing")
        print(name, info["CFBundleShortVersionString"], info["CFBundleVersion"])


verify("dist/AltServer.zip", "AltServer.app/Contents/", "MacOS/AltServer")
verify("dist/AltStore.ipa", "Payload/AltStore.app/", "AltStore")
verify_app_group("dist/AltStore.ipa", [
    "Payload/AltStore.app/AltStore",
    "Payload/AltStore.app/PlugIns/AltWidgetExtension.appex/AltWidgetExtension",
])
