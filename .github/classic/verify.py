import plistlib
from zipfile import ZipFile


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
