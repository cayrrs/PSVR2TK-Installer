import os
import shutil

from github import Github
from pathlib import Path
import zipfile

defaultInstallPath = r"C:\Program Files (x86)\Steam\steamapps\common\PlayStation VR2 App\SteamVR_Plug-In\bin\win64"


def verifyFilePath(directory):
    if not directory:
        return "unknown"
    directory = Path(directory)
    if (directory / "driver_playstation_vr2_orig.dll").exists():
        return "installed"
    if (directory / "driver_playstation_vr2.dll").exists():
        return "ready"
    return "unknown" 

def uninstall(directory):   
    for item in Path(directory).iterdir():
        if item.name == "driver_playstation_vr2_orig.dll":
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()
    folder = Path(directory)
    (folder / "driver_playstation_vr2_orig.dll").replace(folder / "driver_playstation_vr2.dll")
    return


def install(directory, report):
    report("Fetching latest release of Toolkit...")
    release = Github().get_repo("BnuuySolutions/PSVR2Toolkit").get_releases()[0]
    asset = next(
        (a for a in release.get_assets() if a.name == "PSVR2TK-win64-Windows.zip"),
        None,
    )
    if asset is None:
        raise RuntimeError(f"PSVR2TK-win64-Windows.zip not found in {release.tag_name}")
    report("Downloading latest release of Toolkit...")
    asset.download_asset(str(Path(directory) / asset.name))
    report("Renaming driver dll...")
    os.rename(str(Path(directory) / "driver_playstation_vr2.dll"), str(Path(directory) / "driver_playstation_vr2_orig.dll"))
    report("Extracting toolkit...")
    with zipfile.ZipFile(str(Path(directory) / asset.name), "r") as zf:
        zf.extractall(str(Path(directory)))
    report("Cleaning up...")
    (Path(directory) / asset.name).unlink()
    report("Finished!")
    return




