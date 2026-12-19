# Day 15 command log - Docker refresher (2026-12-19)

The commands that matter, in the order they ran, with outcomes.
No secret values ever: credentials are referenced by where they live.

```bash
# Build the first image from the staged context in week3/docker/
docker build -t derekowusubekoe/lab-app:1.0.0 .
docker run -d --name lab-app-test -p 8001:8000 derekowusubekoe/lab-app:1.0.0
```

Result: image built (b3bd449b341b, 415 MB), but the container exited immediately.

```bash
# Troubleshoot the dead container, in order
docker ps -a
docker logs lab-app-test
ls -la app/
```

Result: Exited (1); logs end in PermissionError on '/app/app/cache.py'; cache.py is mode 640, siblings 644. Issues log entry 1.

```bash
# Fix ownership and permissions, rebuild, retest
# (Dockerfile app copy step edited to: COPY --chown=appuser:appuser app/ ./app/)
chmod 644 app/cache.py
docker build -t derekowusubekoe/lab-app:1.0.0 .
docker run -d --name lab-app-test -p 8001:8000 derekowusubekoe/lab-app:1.0.0
docker exec lab-app-test whoami
curl -s http://localhost:8001/health
```

Result: container Up (healthy); whoami returns appuser; /health returns {"status":"healthy","service":"crewsite-smartlead","version":"0.1.0"}.

```bash
# Scan the image and keep the raw output as evidence
trivy image derekowusubekoe/lab-app:1.0.0 | tee scan-summary.txt
```

Result: 215 findings. CRITICAL 1 (CVE-2026-144304, certifi 2026.7.22, fix 2026.10.18); 202 of the 215 are Debian base-image packages.

```bash
# First certifi fix attempt (wrong) and the correction
echo "certifi==2026.10.18" >> requirements.txt   # appended a duplicate pin; build failed, ResolutionImpossible
sed -i '$d' requirements.txt                     # remove the appended line
sed -i '/^certifi==/s/2026\.7\.22/2026.10.18/' requirements.txt
grep -n certifi requirements.txt                 # exactly one line: 5:certifi==2026.10.18
```

Result: issues log entry 2. The requirements file already pinned certifi at line 5; pins in a freeze are edited in place.

```bash
# Rebuild, retest, rescan the fixed image
docker build -t derekowusubekoe/lab-app:1.0.0 .
docker rm -f lab-app-test
docker run -d --name lab-app-test -p 8001:8000 derekowusubekoe/lab-app:1.0.0
curl -s http://localhost:8001/health
trivy image derekowusubekoe/lab-app:1.0.0 | tee scan-summary.txt
```

Result: image a41ca611b5f7; container Up (healthy); rescan CRITICAL 0, total 214. Readable summary regenerated at scan-summary.md.

```bash
# First publish attempt (failed)
docker push derekowusubekoe/lab-app:1.0.0
```

Result: push access denied, insufficient_scope. The `derekowusubekoe` namespace does not exist on Docker Hub; the actual Hub username is `dbekoe1`. Issues log entry 3.

```bash
# Retag under the real account and publish with a token, not the account password
docker tag derekowusubekoe/lab-app:1.0.0 dbekoe1/lab-app:1.0.0
docker logout
docker login -u dbekoe1   # Personal Access Token (Read & Write) pasted at the prompt, never stored in this log
chmod 600 ~/.docker/config.json
docker push dbekoe1/lab-app:1.0.0
```

Result: pushed; registry digest dbekoe1/lab-app@sha256:a41ca611b5f70bc7bb028734f21a1f3ca5c255d254b7125d3d1ceacb77a35e30, verified active through the Docker Hub API.
