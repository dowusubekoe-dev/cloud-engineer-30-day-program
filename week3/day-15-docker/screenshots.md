# Day 15 screenshots - Docker build, run, and scan evidence

This day's proof is operational rather than portal-based: image digests, container health, an HTTP health response, and a filed scanner report. No console shots were captured.

- `week3/docker/scan-summary.md` - readable trivy summary of the final image: CRITICAL 0, HIGH 51, MEDIUM 78, LOW 70, UNKNOWN 15, total 214, with the by-target split (202 Debian base, 12 Python).
- `week3/docker/scan-summary.txt` - the raw trivy table output the summary was generated from, kept as machine evidence.
- Browser check of `http://localhost:8001/health` during the session - returned {"status":"healthy","service":"crewsite-smartlead","version":"0.1.0"} from the container running as appuser.
- Docker Hub push record - `dbekoe1/lab-app:1.0.0` at digest sha256:a41ca611b5f70bc7bb028734f21a1f3ca5c255d254b7125d3d1ceacb77a35e30, tag status active, verified through the Docker Hub API after the push.
