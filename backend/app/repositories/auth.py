class AuthRepository:
    def __init__(self, conn):
        self.conn = conn

    def transaction(self):
        return self.conn.transaction()

    def insert(self, name, email, password_hash):
        return self.conn.execute(
            "INSERT INTO users(name,email,password_hash) VALUES (%s,%s,%s) ON CONFLICT(email) DO NOTHING RETURNING id,name,email",
            (name, email, password_hash),
        ).fetchone()

    def find(self, email):
        return self.conn.execute(
            "SELECT id,password_hash FROM users WHERE email=%s", (email,)
        ).fetchone()

    def lock(self, key):
        self.conn.execute(
            "INSERT INTO login_attempts(email_key) VALUES (%s) ON CONFLICT DO NOTHING",
            (key,),
        )
        return self.conn.execute(
            "SELECT failures, locked_until FROM login_attempts WHERE email_key=%s FOR UPDATE",
            (key,),
        ).fetchone()

    def save(self, key, n, end):
        self.conn.execute(
            "UPDATE login_attempts SET failures=%s,locked_until=%s WHERE email_key=%s",
            (n, end, key),
        )
