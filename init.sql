-- DB and user are already created by docker-compose POSTGRES_* env vars.
-- Keep this file idempotent so initialization does not fail.
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
