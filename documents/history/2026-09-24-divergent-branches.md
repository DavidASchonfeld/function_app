# "Divergent branches" error when syncing

## The problem
"Sync Changes" failed with `fatal: Need to specify how to reconcile divergent branches.`

It happened because two copies of `main` each got a new commit:
- **On GitHub:** Azure's Deployment Center added a deploy workflow file (`.github/workflows/main_function-one.yml`).
- **On my computer:** I committed the first version of the app.

Both histories started from the same commit and then split in two directions. Git wouldn't guess how to join them back together.

## The fix
```bash
git pull --rebase origin main   # put my commit on top of GitHub's
git push origin main
```

## Why it works
A rebase takes my local commit off, downloads GitHub's new commit, and then puts my commit back on top. The history becomes one straight line again:

```
Initial commit -> Azure workflow -> My app
```

The two commits touched different files, so there was nothing to conflict.

## Preventing it next time
```bash
git config --global pull.rebase true
```
With this setting, every pull (including "Sync Changes") does the rebase for you.
