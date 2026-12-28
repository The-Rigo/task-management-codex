COLUMNS = "id,title,description,priority,status,due_date,created_at"


class TaskRepository:
    def __init__(self, conn):
        self.conn = conn

    def add(self, owner, fields):
        return self.conn.execute(
            f"INSERT INTO tasks(owner_id,title,description,priority,due_date) VALUES (%(owner)s,%(title)s,%(description)s,%(priority)s,%(due_date)s) RETURNING {COLUMNS}",
            dict(fields, owner=owner),
        ).fetchone()

    def get(self, owner, id):
        return self.conn.execute(
            f"SELECT {COLUMNS} FROM tasks WHERE owner_id=%s AND id=%s", (owner, id)
        ).fetchone()

    def page(self, owner, page, status, priority):
        where = "owner_id=%s"
        args = [owner]
        if status:
            where += " AND status=%s"
            args.append(status)
        if priority:
            where += " AND priority=%s"
            args.append(priority)
        with self.conn.transaction():
            self.conn.execute(
                "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
            )
            total = self.conn.execute(
                "SELECT count(*) AS n FROM tasks WHERE " + where, args
            ).fetchone()["n"]
            items = self.conn.execute(
                f"SELECT {COLUMNS} FROM tasks WHERE {where} ORDER BY created_at DESC,id DESC LIMIT 20 OFFSET %s",
                args + [(page - 1) * 20],
            ).fetchall()
        return dict(items=items, total=total, page=page, page_size=20)

    def update(self, owner, id, changes):
        allowed = {"title", "priority", "description", "status", "due_date"}
        if not changes or not changes.keys() <= allowed:
            raise ValueError("Invalid fields")
        assignments = ", ".join(f"{field}=%s" for field in changes)
        return self.conn.execute(
            f"UPDATE tasks SET {assignments} WHERE owner_id=%s AND id=%s RETURNING {COLUMNS}",
            [*changes.values(), owner, id],
        ).fetchone()

    def remove(self, owner, id):
        return self.conn.execute(
            "DELETE FROM tasks WHERE owner_id=%s AND id=%s RETURNING id", (owner, id)
        ).fetchone()
