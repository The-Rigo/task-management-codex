#!/bin/sh
set -eu
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" <<'SQL'
\getenv app_password APP_PASSWORD
CREATE ROLE tasks_app LOGIN PASSWORD :'app_password';
CREATE DATABASE personal_tasks_test;
REVOKE CONNECT ON DATABASE personal_tasks_test FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO tasks_app;
SQL
