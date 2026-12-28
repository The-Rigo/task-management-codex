"""Prepare a dedicated Neon database. Run locally with the backend virtualenv."""

import os
import re
import secrets
import subprocess
from getpass import getpass
from pathlib import Path

import certifi
import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict


def prepare(admin, password):
    with psycopg.connect(**admin) as db:
        if not db.execute("SELECT 1 FROM pg_roles WHERE rolname='tasks_app'").fetchone():
            # Neon requires the original password over the verified TLS connection.
            db.execute(sql.SQL("CREATE ROLE tasks_app LOGIN PASSWORD {}").format(
                sql.Literal(password)
            ))
        db.execute("GRANT USAGE ON SCHEMA public TO tasks_app")
    # Check credentials before applying migrations to an existing project.
    with psycopg.connect(**dict(admin, user="tasks_app", password=password)) as db:
        if db.execute("SELECT pg_has_role(current_user, 'neon_superuser', 'MEMBER') "
                      "FROM pg_roles WHERE rolname='neon_superuser'").fetchone() == (True,):
            raise SystemExit("Use a dedicated project with a non-admin tasks_app role.")


def parse_owner_url(value):
    value = value.strip()
    if not value.startswith(("postgresql://", "postgres://")):
        raise ValueError("Copia solo la URL de Neon, sin psql, comillas ni DATABASE_URL=.")
    try:
        params = conninfo_to_dict(value)
    except psycopg.Error:
        raise ValueError("URL incorrecta. Copia la cadena completa desde Connect.") from None
    host = params.get("host", "").lower()
    if not re.fullmatch(r"ep-[a-z0-9-]+(?:[.][a-z0-9-]+)+[.]neon[.]tech", host):
        raise ValueError("Usa el servidor de Neon con formato ep-...neon.tech.")
    if any(not params.get(k) for k in ("user", "password", "dbname")):
        raise ValueError("Falta el usuario, la clave o la base en la URL de Neon.")
    if params.get("port", "5432") != "5432":
        raise ValueError("Usa el puerto 5432 de Neon.")
    endpoint, suffix = host.split(".", 1)
    direct = endpoint.removesuffix("-pooler") + "." + suffix
    return dict(host=direct, port="5432", user=params["user"],
                password=params["password"], dbname=params["dbname"])


def railway_credentials(admin, path):
    prefix = "postgresql://tasks_app:"
    suffix = (f"@{admin['host']}/{admin['dbname']}"
              "?sslmode=require&channel_binding=require")
    if not path.exists():
        with path.open("x", encoding="utf-8") as file:
            file.write(
                f"DATABASE_URL={prefix}{secrets.token_hex(32)}{suffix}\n"
                f"JWT_SECRET={secrets.token_hex(32)}\n"
                f"LOGIN_KEY_SECRET={secrets.token_hex(32)}\n"
                "JWT_ISSUER=personal-tasks\nJWT_AUDIENCE=personal-tasks-web\n"
            )
    values = dict(line.split("=", 1) for line in path.read_text().splitlines() if "=" in line)
    match = re.fullmatch(re.escape(prefix) + "([0-9a-f]{64})" + re.escape(suffix),
                         values.get("DATABASE_URL", ""))
    if not match:
        raise SystemExit("Revisa .env.railway. La URL no corresponde a esta base.")
    return match[1]


def main():
    while True:
        value = getpass("URL del propietario de Neon (Enter sin texto para salir): ").strip()
        if not value:
            return
        try:
            admin = parse_owner_url(value)
            break
        except ValueError as error:
            print(error)
    host = admin["host"]
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", admin["dbname"]):
        raise SystemExit("Use a simple database name.")
    admin.update(sslmode="verify-full", sslrootcert=certifi.where(), connect_timeout="15")
    path = Path(__file__).resolve().parents[1] / ".env.railway"
    password = railway_credentials(admin, path)
    try:
        prepare(admin, password)
    except psycopg.OperationalError as exc:
        if "certificate verify failed" in str(exc):
            raise SystemExit("No se pudo verificar el certificado TLS de Neon.") from None
        raise SystemExit("No se pudo conectar a Neon. Revisa la URL y conserva .env.railway para reintentar.") from None
    except psycopg.Error as exc:
        # Never include the CREATE ROLE statement in console output.
        raise SystemExit(
            f"No se pudo preparar tasks_app (SQLSTATE {exc.sqlstate}). "
            "Conserva .env.railway y revisa los permisos del propietario."
        ) from None
    env = dict(os.environ, FLYWAY_USER=admin["user"], FLYWAY_PASSWORD=admin["password"],
               FLYWAY_URL=f"jdbc:postgresql://{host}:5432/{admin['dbname']}?sslmode=verify-full&sslrootcert=/tmp/neon-ca.pem",
               FLYWAY_CLEAN_DISABLED="true")
    args = ["docker", "run", "--rm"]
    for key in ("FLYWAY_USER", "FLYWAY_PASSWORD", "FLYWAY_URL", "FLYWAY_CLEAN_DISABLED"):
        args.extend(["-e", key])
    folder = Path(__file__).resolve().parent / "migrations"
    args.extend(["-v", f"{certifi.where()}:/tmp/neon-ca.pem:ro"])
    args.extend(["-v", f"{folder}:/flyway/sql:ro", "redgate/flyway:11.8.2"])
    subprocess.run([*args, "migrate", "validate"], env=env, check=True)
    print("Migraciones validadas. Variables privadas listas en .env.railway.")


if __name__ == "__main__":
    main()
