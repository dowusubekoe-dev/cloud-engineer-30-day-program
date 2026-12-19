# Day 15 notes - Docker refresher (2026-12-19)

Goal: take the SmartLead FastAPI app I have been running on Azure Container Apps and package it with a production-shaped Dockerfile: multi-stage build, non-root runtime user, healthcheck, pinned dependencies. Then scan the image and push it to Docker Hub as the base artifact for the Kubernetes days that follow.

What I built:

- Build context staged in `week3/docker/`: a snapshot of the app from the SmartLead repo plus its `requirements.txt`, which is a full freeze (37 pinned lines, transitive dependencies included).
- Dockerfile in two stages on `python:3.12-slim`. The build stage installs into a prefix (`pip install --prefix=/install`); the final stage copies that prefix in, creates `appuser`, runs as that user, and defines a HEALTHCHECK against `/health`. Uvicorn serves `app.main:app` on port 8000.
- Image: `dbekoe1/lab-app:1.0.0`, 415 MB, on Docker Hub at digest `sha256:a41ca611b5f70bc7bb028734f21a1f3ca5c255d254b7125d3d1ceacb77a35e30`. The image was first tagged under a `derekowusubekoe` namespace that does not exist on Hub, so the first push was denied; my Hub username is `dbekoe1`. Issues log entry 3.

What the day actually taught:

- The first container run failed on a file permission I could not see from Azure. `app/cache.py` was mode 640 while every sibling file was 644; inside the image the files are root-owned, so the non-root runtime user could not read it and the app exited with PermissionError. Azure never caught this because the Azure image runs as root. Running as a non-root user is what exposed it. Full write-up in the issues log, entry 1.
- The trivy scan found 215 findings on the first pass, and only 13 of them were in my Python dependencies. The other 202 are Debian OS packages from the slim base image (49 HIGH, most with no fix published yet); the remedy for those is rebuilding on a fresher base, and they are recorded in the scan summary, not hidden.
- The one CRITICAL was in my own dependency set: CVE-2026-144304 in certifi 2026.7.22. I pinned certifi to the fixed release, 2026.10.18, rebuilt, and rescanned: CRITICAL 0, total 214 (12 Python findings left: 2 HIGH, 8 MEDIUM, 2 LOW). My first attempt at the pin appended a duplicate line and pip refused the build outright; entry 2 in the issues log.
- Scan evidence is filed at `week3/docker/scan-summary.md` (readable summary) with the raw trivy output in `scan-summary.txt` beside it.

Decisions and follow-ups:

- The staged `week3/docker/requirements.txt` now differs from the SmartLead repo by exactly one line (the certifi pin). The same one-line edit belongs in the app repo's own requirements.txt; until it lands there, the Azure deployment still runs the vulnerable certifi.
- The source `app/cache.py` in the SmartLead repo is still mode 660. It needs the same permission fix at source so the next snapshot does not re-import the Day 15 bug.
- The Azure Dockerfile still runs as root. That is the older open item from Day 12; today proved why it matters, but fixing it belongs to the Azure track, not this lab image.
