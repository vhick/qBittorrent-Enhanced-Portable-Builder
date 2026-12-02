# qBittorrent Enhanced Edition Portable Builder v1.4

A manually triggered, ZIP + selected PAF installer Windows x64 GitHub Actions builder for [c0re100/qBittorrent-Enhanced-Edition](https://github.com/c0re100/qBittorrent-Enhanced-Edition), with an isolated built-in Python runtime for **qBittorrent Search and Jackett plugins**.

## v1.4 / b1r4 — Independent identity and shared actions

This revision starts from the user-confirmed working v1.3 builder. The application code and Python 3.14.10 configuration logic are unchanged; only launcher version/help text, packaging metadata and the workflow are updated.

- AppID and package directory: `qBittorrentEnhancedPortable.vl` (previously `qBittorrentEnhancedPortable`). The original launcher remains `qBittorrentEnhancedPortable.exe` and Control.Start points to it. Menu name includes `(VL)`. This is an independent package, not the official PortableApps.com listing.
- Shared installer action: `vhick/Portable-Package-Builder@v1.1.0`. Choose exactly one engine: `custom-nsis` (default) or `official` (vendored PortableApps.com Installer 3.9.24 template). Application-specific root `help.html` is generated for the official engine.
- Shared publishing action: `vhick/portable-release-publisher@v1.1.1`. Publishing is opt-in through `publish_release`; unchecked means dry-run. Both formats are verified before publication. The publisher generates SHA256SUMS.txt when publishing. Pruning is off; existing releases are not overwritten or deleted.
- A release tag contains the resolved upstream version, b1r4, builder commit, selected engine and run/attempt number. This avoids conflicting tags for separate builds whose binary/archive timestamps may differ. Repeated publishing creates separate releases, not replacement uploads.
- The v1.3 targeted test discovery and 15-second launcher self-test are retained. Old `tests/test_builder.py` is ignored; delete obsolete v1.1 files when convenient. No user Data belongs in this builder repository.

## Migrate an existing v1.3 portable installation

1. Fully quit qBittorrent and PortableApps Platform. Back up the entire existing portable folder, particularly Data, to a location outside the Platform's PortableApps directory.
2. Rename the existing portable app directory to `qBittorrentEnhancedPortable.vl`. Do not leave another old copy in the Platform's scanned directory. If that new directory already exists, stop and make separate backups rather than merging blindly.
3. Extract the v1.4 application ZIP into a temporary location and replace only App, Other, help.html, and the root launcher in the renamed folder. Keep the existing Data directory intact. Alternatively, select that exact renamed folder when installing the PAF; the ZIP migration is recommended for the first transition because it makes the preserved Data explicit. Never run an installer over a running client.
4. Start the root launcher. Verify saved torrents and plugins, bundled Python path and Jackett connectivity. The launcher updates the managed Python path and matching default download path, but it does not rewrite individual torrent save paths. If files were inside the renamed directory, correct their locations in qBittorrent and recheck before resuming; do not delete or re-download them accidentally.
5. Reopen PortableApps Platform and refresh the menu. Confirm the new (VL) entry launches, then check for updates. A separate AppID is intended to avoid the official update catalog match, but this must be verified with your installed Platform. Old shortcuts and menu favorites may need refreshing.

For an immediate temporary fix on v1.3, after closing both applications and backing up, edit App/AppInfo/appinfo.ini under [Details] to set AppID=qBittorrentEnhancedPortable.vl. Keep Control.Start unchanged. The full v1.4 upgrade aligns the package directory and metadata as well.

## What v1.2 fixes

Previous portable builds isolated the qBittorrent profile, but depended on the Windows computer to have an appropriate Python executable for search plugins. If there wasn't one, or qBittorrent failed to locate it, **all search plugins, including Jackett, could fail together**.

Since v1.2 the builder downloads a verified, official **CPython 3.14.10 Windows x64 embeddable package** from python.org and packages it under `App/Python`. The launcher writes the correct absolute Python path into qBittorrent's own `Data/profile/config/qBittorrent/qBittorrent.ini` `[Preferences]` section (`Search\pythonExecutablePath`), making the path automatically update if the portable drive letter changes. No Python installation, system PATH modification, registry setting, or admin access is required.

Python 3.14.10 was published October 25, 2026 with important security fixes. Because third-party plugin scripts vary, **we cannot guarantee every plugin supports Python 3.14 yet**. The build checks the bundled interpreter and key standard-library modules; running a real search still requires an interactive Windows test.

The original application icon is extracted from the publisher's executable. The original installer is **extracted, never executed**. No plugins are downloaded or installed without user action.

## How to build (browser only)

1. Extract this v1.4 builder ZIP and replace the eight matching repository files in `vhick/qBittorrent-Enhanced-Portable-Builder`, preserving `.github/workflows/build-portable.yml`. Commit to main. Keep the current `tests/test_portable_builder.py`.
2. Open Actions → Build qBittorrent Enhanced Portable (Manual) → Run workflow. Use `upstream_tag: latest` or the exact stable release tag you want (for baseline testing use your previously working tag).
3. Choose `installer_engine: custom-nsis` or `official`. Each build produces a ZIP and exactly one PAF. First validate with `publish_release` unchecked. Download the artifact `qBittorrent-Enhanced-Portable-Windows-x64` within one day.
4. Test the ZIP and chosen PAF on a disposable copy, including a Data-preserving upgrade. Check the Platform updater does not offer the official package for the new AppID. Test search and Jackett again.
5. To publish, launch a fresh workflow with `publish_release` checked. The shared publisher uses the calling repository's GITHUB_TOKEN and job-level contents: write; no PAT is needed. Publication is public if the calling repository is public. Verify upstream source redistribution and licensing obligations before enabling publication.
6. Download packages from the repository's Releases page after publication. The publisher generates SHA256SUMS.txt. Older releases are retained (no pruning). For a new commit, start a new workflow rather than rerunning a job attached to the old commit.

## The final portable ZIP

```text
qBittorrentEnhancedPortable.vl/
├── help.html                              ← application-specific help
├── qBittorrentEnhancedPortable.exe        ← launch this
├── App/
│   ├── qBittorrent/                       ← original untouched program and Qt libraries
│   │   └── qbittorrent.exe
│   ├── Python/                            ← official portable Python 3.14.10
│   │   ├── python.exe
│   │   ├── python314.zip
│   │   ├── python314._pth
│   │   └── ...
│   └── AppInfo/                           ← PortableApps Menu metadata and original icon
│       ├── appinfo.ini
│       ├── appicon.ico
│       └── appicon_*.png
├── Data/
│   ├── profile/                           ← settings, search plugins, cached .torrent files
│   └── Downloads/                         ← default download folder
└── Other/
    ├── PORTABLE-GUIDE.md
    ├── Launcher-Source.cs
    ├── build-info.json
    └── SOURCE-LICENSES.txt
```

`Data` is shipped empty (directories only), so the new ZIP cannot overwrite any personal settings or plugin files when you update correctly.

## Jackett and other search plugins

The **Jackett Python plugin** and the **Jackett server/application** are different programs. Bundling Python makes qBittorrent able to run Python plugins, but **does not install or run the Jackett service**. Keep your existing Jackett server running before you search, and confirm its API key and address are correct.

1. Open qBittorrent Search → **Search plugins…** and confirm the plugin you want is listed and enabled. If needed, install trusted plugins from the [official search-plugins repository](https://github.com/qbittorrent/search-plugins/wiki/Install-search-plugins).
2. Jackett's official plugin is at `https://raw.githubusercontent.com/qbittorrent/search-plugins/master/nova3/engines/jackett.py`. Its `jackett.json` configuration must live **beside the installed `jackett.py` inside the portable profile's search engines folder**, normally `Data\profile\data\qBittorrent\nova3\engines\` (check your actual folder). Do not place API keys in the builder repository.
3. Open the Jackett application and copy its API Key into your existing private `jackett.json`. The default URL is `http://127.0.0.1:9117` when both apps are on the same PC. Restart qBittorrent after editing the config.
4. If the plugin still fails, first check Python in **Tools → Options → Advanced**, then check Jackett's actual server status, URL and API key. An outdated third-party plugin, firewall or proxy can also prevent searches.

**Never share a populated `Data` folder** or `jackett.json`: it can contain passwords, WebUI credentials, torrent history and API keys.

## Portability and upgrade notes

- All normal qBittorrent preferences, search plugins and Jackett plugin configuration are preserved under `Data/profile` using the official `--profile` feature. The launcher patches only the search Python preference and (only if moving drives) a matching old `Data/Downloads` default value. Existing per-torrent save locations are **never** blindly changed.
- A one-time backup of your original preferences is saved as `qBittorrent.ini.portable-pre-python.bak` in the same portable config folder before the first v1.2 edit.
- Settings such as **torrent associations**, **start with Windows**, default-client status and Windows firewall integrations may still write to the host OS if you enable them in the program; this is portable **profile isolation**, not a virtual machine and not a guarantee of zero OS traces.
- Python may be updated in a future builder version because security fixes matter. Using an embedded runtime means you should rebuild periodically when a new supported Python version is available.
- The GitHub workflow checks official Python SHA-256 against the published Python Software Foundation hash and checks the GitHub qBittorrent release digest when available.
- **Compatibility limit:** a plugin may rely on removed Python modules or break with a newer interpreter. If only one plugin fails and others work, the plugin is likely the problem; do not wipe your entire `Data` folder.

## Testing / troubleshooting

The workflow tests the actual bundled Python executable, several standard modules used by plugins, original icon and compiled launcher's headless configuration self-test. The portable ZIP structure is also verified. It does not simulate a real Windows desktop qBittorrent search or a live Jackett server connection.

If a GitHub build fails, download the failed run's logs ZIP and share that ZIP. If a plugin fails after the app starts, a screenshot of the exact Search error and Python executable field is more useful than deleting existing profiles.

## Validation and redistribution

13 local tests cover the v1.3 behavior, simulated ZIP packaging, isolated identity, root help and rejection of a legacy AppID/private Data. The Windows build, shared NSIS compilation, updater recognition and actual installer upgrade have not been run locally. The shared installer engine's use of vendor template source does not imply PortableApps.com endorsement.

The official application is GPL-licensed. Review and fulfill corresponding-source and license-notice requirements for the exact binary being redistributed (see upstream tagged source in Other/build-info.json), plus CPython and all included third-party components. A link or automated installer alone does not certify licensing compliance. The release publisher accepts only ZIP and PAF assets; arrange any additional required corresponding-source distribution separately.
