# Day 17 screenshots - Troubleshooting evidence

Terminal screenshots captured during the session, filed in `screenshots/`:

- `screenshots/01-break1-imagepullbackoff.png` - Break 1 progression in one frame: the new pod Pending at 1s, ImagePullBackOff at 88s, ErrImagePull at 112s, with both original pods Running throughout.
- `screenshots/02-break1-rollback.png` - Fix 1: `rollout undo`, "deployment lab-app successfully rolled out", the stuck pod Terminating, and the endpoints restored to the baseline IPs.
- `screenshots/03-break2-crashloopbackoff.png` - Break 2 progression: the replacement pod ContainerCreating, then CrashLoopBackOff with restarts climbing 3 to 5, original pods still serving.
- `screenshots/04-break2-fix.png` - Fix 2: Secret patched, rollout restarted and completed, two fresh pods 1/1 Running with 0 restarts, endpoints repointed to the new pod IPs.

Recorded as terminal text in the command log rather than screenshots: the Break 1 describe events (`not found` from the registry), the Break 2 log tail (`sqlalchemy.exc.ArgumentError`), Break 3's empty endpoints (`<none>`), and the closing in-cluster curl returning the healthy JSON after the selector was restored.
