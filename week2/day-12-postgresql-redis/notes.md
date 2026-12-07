# Day 12 notes - PostgreSQL and Redis data layer (2026-12-04 to 2026-12-07)

Goal: SmartLead off its SQLite file and onto a real data layer -
PostgreSQL Flexible Server for the data, Azure Managed Redis for the
cache - with the migration run as a Container Apps job, not by hand.

What stands: psql-smartlead (PostgreSQL 15, Standard_B2s - the B1ms SKU
was refused in eastus2 - VNet-integrated in snet-data, database
`smartlead`, SSL required) and redis-smartlead (Azure Managed Redis;
Azure Cache for Redis is retired for new instances). The app and the
migration job both take DATABASE_URL from a Key Vault reference through
the id-smartlead identity.

The migration failed from 2026-12-04 to 2026-12-07. Three separate
faults, each found with evidence, none guessed:

1. The Key Vault `database-url` secret was not a connection string at
   all (14 characters, set on 2026-12-04). Shape tests (length and
   pattern checks only, the value never printed) caught it. My first
   re-set pasted the literal placeholder text instead of the password;
   the shape test caught that too.
2. Alembic could not parse a percent-encoded password. alembic/env.py
   passed DATABASE_URL through configparser, which treats % as
   interpolation syntax, so the %40 in the encoded password raised
   ValueError before any connection was attempted. Found by running the
   migration image in a one-off diagnostic container and reading its
   traceback. Fixed in the app: the URL is escaped before it is handed
   to the config, with the reason written in a comment. Proven locally
   against a test PostgreSQL with a password containing @ before the
   image was rebuilt.
3. The password in the (now well-formed) URL did not match the server.
   With faults 1 and 2 fixed, PostgreSQL answered "password
   authentication failed for user smartleadadmin". Resolved on
   2026-12-07: I reset the server admin password to a new
   letters-and-numbers password and re-set the Key Vault secret to
   match in the same sitting. The same password is what Terraform now
   expects for its postgres_admin_password variable.

Two platform lessons recorded so I do not relearn them: the Container
Apps environment has no log destination, so job failures left no logs
anywhere (the Dec 4 error text is unrecoverable), and attaching Log
Analytics through Terraform is not an option here - the provider marks
the workspace id ForceNew and would replace the environment, the app,
and the job. The migration job also kept receiving the stale secret it
was created with; recreating the job through a Terraform replace fixed
its binding, and the verification run succeeded (a no-op, because the
migration was already in).

Proof: the migration executed against production on 2026-12-07 -
"Running upgrade -> c0d1c10f1a86, create leads table", alembic at head
(output saved in smartlead-on-azure/terraform/day12-migration-output.txt).
Revision ca-smartlead--dec07 runs Healthy on 100% traffic, and a test
lead posted through the API (201) read back from PostgreSQL, a row that
cannot exist in the old SQLite file.

Step 4 (same day): explicit pool settings in app/database.py -
pool_size=10, max_overflow=5, pool_timeout=30, pool_recycle=1800,
pool_pre_ping=True, applied to PostgreSQL only; SQLite keeps its stock
configuration for local dev and tests. 13 tests pass.

PostgreSQL and Redis are paid resources kept standing past the day
because Day 12's checkpoint work (migration proof, pool settings,
cache-aside) runs across several days; that is the recorded reason
under the week rule.
