# Trivy scan summary — derekowusubekoe/lab-app:1.0.0

Scanned 2026-12-19 with trivy (vulnerability database current at scan time). Raw table output is kept in `scan-summary.txt` beside this file.

## Totals

| Severity | Count |
|---|---|
| HIGH | 51 |
| MEDIUM | 78 |
| LOW | 70 |
| UNKNOWN | 15 |
| **Total** | **214** |

## By target

| Target | Type | Total | CRITICAL | HIGH | MEDIUM | LOW |
|---|---|---|---|---|---|---|
| derekowusubekoe/lab-app:1.0.0 (debian 13.8) | debian | 202 | 0 | 49 | 70 | 68 |
| Python | python-pkg | 12 | 0 | 2 | 8 | 2 |

## CRITICAL findings (0)

None.

## HIGH findings (51)

| CVE | Package | Installed | Fixed | Target |
|---|---|---|---|---|
| CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-91094 | dpkg | 1.22.22 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78409 | libsmartcols1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78410 | libsmartcols1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-119373 | libsqlite3-0 | 3.46.1-7+deb13u2 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-119374 | libsqlite3-0 | 3.46.1-7+deb13u2 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-119379 | libsqlite3-0 | 3.46.1-7+deb13u2 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-119586 | libsqlite3-0 | 3.46.1-7+deb13u2 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-16742 | libsystemd0 | 257.13-1~deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2025-69720 | libtinfo6 | 6.5+20250216-2 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-16742 | libudev1 | 257.13-1~deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-76642 | libuuid1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78408 | libuuid1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78409 | libuuid1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78410 | libuuid1 | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-76642 | login | 1:4.16.0-2+really2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78408 | login | 1:4.16.0-2+really2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78409 | login | 1:4.16.0-2+really2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78410 | login | 1:4.16.0-2+really2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-76642 | mount | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78408 | mount | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78409 | mount | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78410 | mount | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2025-69720 | ncurses-base | 6.5+20250216-2 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2025-69720 | ncurses-bin | 6.5+20250216-2 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-9538 | perl-base | 5.40.1-6+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-48818 | starlette | 0.50.0 | 1.1.0 | Python |
| CVE-2026-54283 | starlette | 0.50.0 | 1.3.1 | Python |
| CVE-2026-76642 | util-linux | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78408 | util-linux | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78409 | util-linux | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |
| CVE-2026-78410 | util-linux | 2.41.5-0+deb13u1 | — | derekowusubekoe/lab-app:1.0.0 (debian 13.8) |

## Reading this scan

- OS-package findings come from the `python:3.12-slim` Debian base and are remediated by rebuilding on a newer base image; they are recorded here, not hidden.
- Python-package findings are in the pinned dependencies from `requirements.txt`; a fix means bumping the pin, re-running the test suite, and rebuilding.
- This scan is a snapshot of the 1.0.0 image as built on the scan date; it is not a guarantee about later disclosures.
