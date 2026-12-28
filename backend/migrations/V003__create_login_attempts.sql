CREATE TABLE login_attempts (
    email_key text PRIMARY KEY,
    failures smallint NOT NULL DEFAULT 0,
    locked_until timestamptz,
    CHECK ((failures BETWEEN 0 AND 4 AND locked_until IS NULL)
        OR (failures = 5 AND locked_until IS NOT NULL))
);

GRANT SELECT, INSERT, UPDATE (failures, locked_until) ON login_attempts TO tasks_app;
