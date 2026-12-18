from pathlib import Path
from PyInstaller.utils.hooks import collect_dynamic_libs

root = Path(SPECPATH).resolve().parents[1]

a = Analysis(
    [str(root / "main.py")],
    pathex=[str(root)],
    binaries=collect_dynamic_libs("mediapipe"),
    datas=[
        (str(root / "IU/pictures"), "IU/pictures"),
        (str(root / "IU/sounds"), "IU/sounds"),
        (str(root / "vision/pose_landmarker_full.task"), "vision"),
    ],
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="PyVision", console=False,
          target_arch="arm64", argv_emulation=False)
coll = COLLECT(exe, a.binaries, a.datas, name="PyVision")
app = BUNDLE(
    coll, name="PyVision.app", icon=str(Path(DISTPATH).parent / "PyVision.icns"),
    bundle_identifier="org.pyvision.solutions", version="0.1.2",
    info_plist={
        "CFBundleDisplayName": "PyVision",
        "LSMinimumSystemVersion": "14.0",
        "NSCameraUsageDescription": "PyVision usa tu cámara para analizar tu postura durante las sesiones de trabajo.",
    },
)
