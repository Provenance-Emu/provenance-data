# Plus availability

[Edit the shared JSON on GitHub](https://github.com/Provenance-Emu/provenance-data/edit/master/features/features.json) and propose a branch and pull request. Change only the relevant `enabled` boolean after the app is publicly available. TestFlight availability alone does not count.

| Key | Changes the wording in |
|---|---|
| `iFlyAvailable` | Provenance and iCube |
| `iCubeAvailable` | Provenance and iFly |

Both flags are global. Leave platform, app type and version rules off these entries. These keys never grant or revoke purchases.

[Open Plus availability](https://github.com/Provenance-Emu/provenance-data/actions/workflows/features.yml) to see proposed values on a PR or compare master with [the live file](https://data.provenance-emu.com/features/features.json) after a merge. Run the workflow on master to check again. The scheduled check runs every six hours. Locally run `python3 scripts/check_features.py --live` from the repository root.

If the live check fails, inspect the Pages deployment before editing again. Revert the change via PR for rollback. A matching live file does not clear device caches. Provenance uses a one-hour fetch cache. iFly and iCube can reuse their last successful result for six hours or longer offline. Reopen each app after its refresh interval and check the Plus wording.
