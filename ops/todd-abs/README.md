# Audiobookshelf releases for abs.toddutterback.com

The fork's `master` tracks upstream. The initial Collections branch is `todd/collections`, based on v2.39.0. Future release branches are named `todd/releases/vX.Y.Z` and start at an upstream stable tag.

## Prepare and push a release

From a regular clone of the fork checked out on a Collections branch, choose the tag from the [upstream releases](https://github.com/advplyr/audiobookshelf/releases).

```bash
ops/todd-abs/prepare vX.Y.Z origin/todd/collections
git diff vX.Y.Z...HEAD
git push -u origin HEAD
```

After your first upgrade, pass the most recently deployed release branch as the second argument, such as `origin/todd/releases/vX.Y.Z` with the **previous** version. The script copies your commits onto the new tag. If Git reports a conflict, resolve it while preserving upstream behavior, stage the resolutions, then run `git cherry-pick --continue`. Never force-push a deployed release branch.

## Stage and deploy

Run these from the Mac or another workstation with SSH access to the ABS host. The default target is `user@192.168.4.85`. Set `ABS_SSH_HOST` to use an equivalent SSH alias.

```bash
ops/todd-abs/release stage todd/releases/vX.Y.Z
ops/todd-abs/release deploy todd/releases/vX.Y.Z
```

Staging resolves the GitHub branch to a commit, builds the image on the host, and checks it against a copy of the running database and metadata. Audio files are read-only and staging is on an internal network. The smoke check signs in using a temporary password on the cloned account, reads US Presidents and progress, fetches a cover, starts a playback session, and fetches a byte range. It also checks that the frontend contains the Collections features. Staging removes the temporary service and copy afterward. Build logs are at `/opt/audiobookshelf/release-builds/<commit>/build.log`.

Deploy requires a passing staging record for the exact commit and image. If the live image changed after staging, stage again. Deployment takes an integrity-checked backup under `/opt/audiobookshelf/upgrade-backups`, updates the Compose image, then verifies the local and public version. If startup or verification fails, it attempts to restore the old Compose override, database, and metadata. Production uses the custom image's built-in frontend. Refresh the public collection page after a successful deploy to confirm Grid, List, the unread toggle, and the montage picker.

Keep the previous image and its matching backup together. If rolling back after a successful deploy, backing up the upgraded database first preserves any listening progress recorded since the cutover.
