# Migrating JSFX packages to `jsfx/`

The plugins now have new ReaPack identities and installed paths. Their code versions are unchanged.
The repository URL is unchanged too. **Installing the new packages and replacing old project FX are two separate tasks.**

## Choose a procedure

| Your situation | What to do |
|---|---|
| You have never installed these plugins | Use the [normal installation instructions](../README.md#install-jsfx-plugins). No migration is needed. |
| You already installed them and want a fresh installation | **Recommended default: [clean reinstall](#recommended-clean-reinstall).** Remove the old repository, import it again and install the new packages. Then check any old projects. |
| You need old and new copies available while checking many projects | Use the [gradual migration](#alternative-gradual-migration). Keep the old packages until all affected project copies have been verified. |
| You only clicked Synchronize | Read [the outcome table](#what-if-you-only-synchronize). Synchronization alone is not a project migration. |

> [!IMPORTANT]
> Reinstalling packages does not automatically replace old FX references in saved projects.
> If you have old projects, complete the project checks below before calling the migration finished.

## Recommended: clean reinstall

This is the default route for existing **ReaPack-managed** installations. Manual copies in other
folders are not removed by uninstalling this repository and may still appear in the FX browser.

### Step 1 — Save what you need before uninstalling

Stop playback and prepare the backups below. Then close the affected projects and work in an empty
project during removal and installation.

| What you need to preserve | How to preserve it |
|---|---|
| Existing projects, routing and automation | Save a separate backup `.rpp` for each affected project. Do not overwrite the only copy. |
| Current settings of an old FX instance | Use its **+ → Save preset** menu with a recognizable name. Use different names for instances with different settings. Export the preset library if you need a separate backup file. |
| Custom package files, especially CCScope’s CC table | Copy them to a backup folder outside the ReaPack-managed installation. |
| A way to restore the old plugins if needed | Copy the old plugin folders, including their required includes and BloomScope actions, to that backup folder. A project backup does not contain these source files. |

Find the resource folder with **Options → Show REAPER resource path in explorer/finder**.
The old ReaPack effect folders are under `Effects/solyarisoftware reaper/<tool>/`; BloomScope’s
old actions are under `Scripts/solyarisoftware reaper/bloomscope/`.

If old FX files are already missing, keep the project unmodified. Use existing backups if settings
or custom files cannot be recovered; do not assume another synchronization restores them.

### Step 2 — Remove the old repository and its installed packages

1. Open **Extensions → ReaPack → Manage repositories**.
2. Select **solyarisoftware reaper**, right-click and choose **Uninstall**.
3. Confirm the removal. This removes the repository and all packages installed from it.

**Remove this repository, not the ReaPack extension itself.** You still need ReaPack for the next step.
Do not delete your project or backup folders.

### Step 3 — Import the repository again and install the new packages

1. Open **Extensions → ReaPack → Import repositories** and paste the same URL:

   ```text
   https://github.com/solyarisoftware/reaper/raw/master/index.xml
   ```

2. Confirm the import and open **Extensions → ReaPack → Browse packages**.
3. Search for the tool, check its **`jsfx/<tool>` category**, choose **Install**, then **Apply**.
   Repeat for each tool you want. If your configuration already installed it during import,
   check that it is the new-category package rather than installing another copy.
4. Open the FX browser (**View → FX browser**) and use **FX → Scan for new plugins (F5)**.
   Its cached list may still contain removed files and omit the newly installed JSFX.
   Close the browser with **Esc** without adding an effect: project replacement happens in Step 4.
   A full plugin-cache clear is not required for this migration.

| Tool | Category to select | Code version |
|---|---|---|
| StagePan | `jsfx/stagepan` | 0.3.0 |
| BloomScope | `jsfx/bloomscope` | 0.1.20 |
| CCScope | `jsfx/ccscope` | 0.17.0 |
| PolyTrills | `jsfx/polytrills` | 0.1.0 |

**Check the category, not just the name or version.** The new package may have the same displayed
name and version as the old one. If `jsfx/` categories are not visible, refresh this repository
from **Manage repositories** before proceeding.

If you only use new projects, installation is complete. If you have old projects, continue below.

### Step 4 — Replace and check FX in a project copy

1. Open a copy of an affected project, not its only original.
2. In the track’s FX chain, select the old instance and choose **FX → Replace FX…**
   (`Ctrl+R` with the default shortcuts). Select the intended new `jsfx/` copy.
   Enable the FX browser’s JSFX filename display if the names are ambiguous.
3. **Restore the saved settings; do not rely on Replace FX to copy them.** Select the saved
   preset; import its library first if needed.
4. Check the result against the table below, then save the migrated copy under a distinct name.
   Repeat for other affected instances and projects.

| Check | Migration is successful when… |
|---|---|
| Loaded FX | REAPER loads the intended new file, not a leftover manual copy or a missing old path. |
| Settings and presets | The required parameter values match the intended settings. |
| Routing | Audio/MIDI routing and pin assignments are correct. |
| Automation and parameter links | Playback controls the intended parameters of the new instance. A preset is not a backup of project automation. |
| CCScope customization | The intended CC names/colors have been restored from the backup without replacing new code blindly. |
| BloomScope actions | Toolbar/custom-action references use the new script paths, and the intended helpers have been restarted. |
| Playback | The intended processing works without two copies of a MIDI generator or panner running in series. |

REAPER documents that **Replace FX preserves routing**. Treat settings, presets and automation
as checks to perform, not as an automatic-preservation guarantee.

A native REAPER 7.86 check replaced manual StagePan 0.3.0 with the new ReaPack 0.3.0 copy:
**L/R −12.125 / 8.25 reset to −100 / 100**. After restoring the settings, saving and reopening
retained the new path and values. That check had no automation envelopes or nonempty named
preset under test, so it does not establish their automatic transfer.

BloomScope’s included actions are now under `Scripts/solyarisoftware reaper/jsfx/bloomscope/`.
Follow the [BloomScope guide](../jsfx/bloomscope/README.md): the loop companion requires exactly
one BloomScope on the selected track. Its user color file in `Data/bloomscope/colors.txt` is not moved.

> [!WARNING]
> A successful download is not proof that an old project has been migrated. Keep the original
> projects and backups until the migrated copies have passed these checks.

## Alternative: gradual migration

Use this if you need the old installation available while checking project copies.

1. In **Browse packages**, enable **Pin current version** on each old package and click **Apply**.
   ReaPack documents that a pin prevents automatic updates and obsolete-package detection.
2. Refresh the repository and deliberately install the new `jsfx/<tool>` packages.
3. Perform [Step 4](#step-4--replace-and-check-fx-in-a-project-copy) on project copies, checking
   file paths carefully because old and new names may be identical.
4. When every affected project has been verified, use **Uninstall → Apply** on the **old packages**
   in **Browse packages**. Do not uninstall the whole repository here: it also owns the new packages.

## What if you only synchronize?

The result depends on **Install new packages when synchronizing** and your decision about old,
obsolete packages. If **Prompt to uninstall obsolete packages** is enabled, ReaPack asks whether
to keep or remove them. Pinned packages are excluded from obsolete detection.

| Install new packages automatically | Old package choice | Result |
|---|---|---|
| Off | Keep | Only the old installation remains. The new packages are not installed automatically. |
| On | Keep | Old and new installations coexist. Old project instances are not automatically replaced. |
| Off | Remove | Old files are removed, but the new packages are not installed automatically. Projects may have missing FX. |
| On | Remove | New packages are installed, but old project references are not rewritten. Projects may still have missing FX. |

These rows describe the keep/remove decision when obsolete-package removal is offered; they are
not a promise that every configuration displays that prompt. **None of the four outcomes completes
the project checks for you.** If you want one clear route, use the recommended clean reinstall above.

## Package paths: before and after

| Tool | Previous package path | New package path |
|---|---|---|
| StagePan | `stagepan/stagepan.jsfx` | `jsfx/stagepan/stagepan.jsfx` |
| BloomScope | `bloomscope/bloomscope.jsfx` | `jsfx/bloomscope/bloomscope.jsfx` |
| CCScope | `ccscope/ccscope.jsfx` | `jsfx/ccscope/ccscope.jsfx` |
| PolyTrills | `polytrills/polytrills.jsfx` | `jsfx/polytrills/polytrills.jsfx` |

For example, the ReaPack-installed StagePan file moves from
`Effects/solyarisoftware reaper/stagepan/stagepan.jsfx` to
`Effects/solyarisoftware reaper/jsfx/stagepan/stagepan.jsfx`.
If your old code version differs from the version table, also review the plugin’s changelog.

## References

- [ReaPack user guide](https://reapack.com/user-guide)
- [REAPER 7.86 user guide](https://www.reaper.fm/userguide/ReaperUserGuide786c.pdf)
- [ReaPack packaging documentation](https://github.com/cfillion/reapack-index/wiki/Packaging-Documentation)
- [Plugin guides](../README.md#jsfx-plugins)
