#!/usr/bin/python3

# Copyright (C) 2019-2025
# Julian Valentin, Daniel Spitzer, LTeX+ Development Community
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import hashlib
import os
import pathlib
import shutil
import tarfile
import tempfile
import urllib.request

# combo/233-234-237-238 only, not intended for upstream: lsp-cli-plus with
# regulad's pull requests ltex-plus/lsp-cli-plus#68, #70, #71 and #72, built
# from regulad/lsp-cli-plus's combo/68-70-71-72 (e167da03) by regulad/jobs's
# ltex-plus/lsp-cli-plus and deployed to regulad's Nexus as a snapshot.
# Upstream has merged all four but released none of them, and its develop
# (d8a0dbf4) differs from that branch only in changelog.xml. The archive is
# pinned by its timestamped version and its SHA-256. Its version is the pom's,
# which names the directory the archive unpacks to.
lspCliVersion = "3.1.0-alpha"
lspCliUrl = ("https://repo.regulad.xyz/repository/maven-snapshots/org/bsplines/lspcli/"
    "3.1.0-pr68.pr70.pr71.pr72-SNAPSHOT/lspcli-3.1.0-pr68.pr70.pr71.pr72-20261203.033643-1.tar.gz")
lspCliSha256 = "7a673a5932c3a6f7ef4d173a2ab667c1b16658bf2ce08194fb12ab9e0118834e"



def main() -> None:
  with tempfile.TemporaryDirectory() as tmpDirPathStr:
    tmpDirPath = pathlib.Path(tmpDirPathStr)

    lspCliArchiveName = f"lsp-cli-plus-{lspCliVersion}.tar.gz"
    lspCliArchivePath = tmpDirPath.joinpath(lspCliArchiveName)
    print(f"Downloading lsp-cli-plus {lspCliVersion} from '{lspCliUrl}' to '{lspCliArchivePath}'...")
    urllib.request.urlretrieve(lspCliUrl, lspCliArchivePath)

    with open(lspCliArchivePath, "rb") as file: sha256 = hashlib.sha256(file.read()).hexdigest()
    assert sha256 == lspCliSha256, f"lsp-cli-plus archive has SHA-256 {sha256}, not {lspCliSha256}"

    print("Extracting lsp-cli-plus archive...")
    with tarfile.open(lspCliArchivePath, "r:gz") as tarFile: tarFile.extractall(path=tmpDirPath)

    lspCliDirPath = tmpDirPath.joinpath(f"lsp-cli-plus-{lspCliVersion}")
    targetDirPath = pathlib.Path(__file__).parent.parent.joinpath("target", "appassembler")

    print("Copying *.jar files...")

    for jarFilePath in lspCliDirPath.joinpath("lib").iterdir():
      shutil.copy(jarFilePath, targetDirPath.joinpath("lib"))

    print("Copying startup scripts...")

    for extension in ["", ".bat"]:
      targetFilePath = targetDirPath.joinpath("bin", f"ltex-cli-plus{extension}")
      shutil.copyfile(lspCliDirPath.joinpath("bin", f"lsp-cli-plus{extension}"), targetFilePath)

      if extension == "":
        mode = os.stat(targetFilePath).st_mode
        mode |= (mode & 0o444) >> 2
        os.chmod(targetFilePath, mode)

    print("Creating .lsp-cli-plus.json...")
    lspCliJson = """
{
  "programName": "ltex-cli-plus",
  "helpMessage": {
    "description": "LTeX+ CLI - Command-line interface for LTeX+ LS",
    "visibleArguments": [
      "--client-configuration",
      "--verbose"
    ]
  },
  "defaultValues": {
    "--hide-commands": true,
    "--server-command-line": "./ltex-ls-plus"
  }
}
""".lstrip()
    with open(targetDirPath.joinpath("bin", ".lsp-cli-plus.json"), "w") as f: f.write(lspCliJson)



if __name__ == "__main__":
  main()
