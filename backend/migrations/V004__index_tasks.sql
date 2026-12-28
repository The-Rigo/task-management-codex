CREATE INDEX tasks_owner_order_idx ON tasks (owner_id, created_at DESC, id DESC);
CREATE INDEX tasks_owner_filter_idx ON tasks (owner_id, status, priority, created_at DESC, id DESC);
