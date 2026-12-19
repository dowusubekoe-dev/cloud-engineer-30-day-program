# Day 15 issues log

## Issue 1: Container exits immediately, PermissionError on app/cache.py

**Symptom.** `docker run` appears to succeed, but the container is not running seconds later. `docker ps -a` shows `lab-app-test` as Exited (1).
**Detection.** A deliberate check with `docker ps -a` right after the run, not luck. The exit code pointed at the logs.
**Troubleshooting.** Followed the sequence in order: `docker ps -a` for state and exit code, `docker logs lab-app-test` for the failure, which ended in `PermissionError: [Errno 13] Permission denied: '/app/app/cache.py'`. Listing the build context showed `cache.py` at mode 640 (`-rw-r-----`) while every sibling file was 644.
**Root cause.** When cache.py was rewritten during the Day 13 Redis cluster work it picked up tighter permissions than the rest of the app. In the image the files are root-owned, so a 640 file is unreadable by the non-root runtime user `appuser`, and Python died on import. Azure never surfaced this because the Azure image runs as root.
**Resolution.** Two layers: `chmod 644 app/cache.py` on the staged file, and the Dockerfile copy step changed to `COPY --chown=appuser:appuser` so ownership is right regardless of source modes. Rebuilt and retested: container Up (healthy), `docker exec lab-app-test whoami` returns `appuser`, `/health` returns the healthy JSON.
**Prevention.** A build is not done until the image has run as its runtime user, not just compiled. When staging a snapshot of an app, audit file modes in the copy; one tight file in a root-owned tree is a silent failure for any non-root user.
**Status.** Resolved.
STAR: yes

## Issue 2: pip ResolutionImpossible, two certifi pins

**Symptom.** The rebuild after the certifi fix failed at the pip install step: `Cannot install certifi==2026.10.18 and certifi==2026.7.22 because these package versions have conflicting dependencies.`
**Detection.** The build error itself; pip named both versions and the conflict plainly.
**Troubleshooting.** Read the collector output in the build log: line 5 of requirements.txt already collected `certifi==2026.7.22` before the appended line was ever reached.
**Root cause.** requirements.txt is a full freeze: it already pins every package including transitive ones, so certifi was pinned at line 5 all along. The fix was appended as a second pin at the end of the file instead of editing the existing pin in place, and pip will not resolve two versions of one package.
**Resolution.** Deleted the appended line, edited line 5 in place to `certifi==2026.10.18`, verified with grep that exactly one certifi pin remained, rebuilt clean. Rescan of the rebuilt image: CRITICAL 0.
**Prevention.** Before adding a pin, grep the requirements file for the package. In a frozen requirements file, versions are edited in place, never appended.
**Status.** Resolved.
