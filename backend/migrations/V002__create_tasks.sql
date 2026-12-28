CREATE TABLE tasks (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id uuid NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    title varchar(200) NOT NULL CHECK (title ~ '[^[:space:]]'),
    description varchar(2000),
    priority text NOT NULL DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
    status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'completed')),
    due_date date,
    created_at timestamptz NOT NULL DEFAULT now()
);

GRANT SELECT, DELETE, INSERT (owner_id, title, description, priority, due_date),
    UPDATE (title, description, priority, status, due_date) ON tasks TO tasks_app;
