import { getDb } from "./schema";

export type OutboxOp = "insert" | "update" | "delete";
export type OutboxEntity = "lead" | "lead_activity" | "task" | "photo";

export interface OutboxRow {
  id: number;
  entity: OutboxEntity;
  entity_id: string;
  op: OutboxOp;
  payload: string;
  attempts: number;
  last_error: string | null;
  created_at: string;
}

export async function enqueue(
  entity: OutboxEntity,
  entityId: string,
  op: OutboxOp,
  payload: unknown,
): Promise<void> {
  const db = await getDb();
  await db.runAsync(
    "insert into outbox (entity, entity_id, op, payload) values (?, ?, ?, ?)",
    [entity, entityId, op, JSON.stringify(payload)],
  );
}

export async function peek(limit = 20): Promise<OutboxRow[]> {
  const db = await getDb();
  return db.getAllAsync<OutboxRow>(
    "select * from outbox order by id asc limit ?",
    [limit],
  );
}

export async function markDone(id: number): Promise<void> {
  const db = await getDb();
  await db.runAsync("delete from outbox where id = ?", [id]);
}

export async function markFailed(id: number, error: string): Promise<void> {
  const db = await getDb();
  await db.runAsync(
    "update outbox set attempts = attempts + 1, last_error = ? where id = ?",
    [error, id],
  );
}
