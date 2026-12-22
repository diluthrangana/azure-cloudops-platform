#!/usr/bin/env bash
set -euo pipefail
APP_PASSWORD=$(cat /run/secrets/app_password)
export APP_PASSWORD
psql --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" --set ON_ERROR_STOP=1 <<'SQL'
\getenv app_password APP_PASSWORD
CREATE ROLE workload LOGIN PASSWORD :'app_password';
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE TABLE records (key varchar(64) PRIMARY KEY, value varchar(200) NOT NULL);
GRANT CONNECT ON DATABASE workload TO workload;
GRANT USAGE ON SCHEMA public TO workload;
GRANT SELECT, INSERT ON records TO workload;
SQL
unset APP_PASSWORD
