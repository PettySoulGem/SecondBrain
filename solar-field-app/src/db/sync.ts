import { isSupabaseConfigured, supabase } from "@/services/supabase";
import { markDone, markFailed, peek } from "./outbox";

// Drains the outbox to Supabase. Called on app foreground and on demand.
// Conflict policy: last-write-wins per field, server timestamp authoritative.
export async function drainOutbox(): Promise<{ processed: number; failed: number }> {
  if (!isSupabaseConfigured) return { processed: 0, failed: 0 };

  let processed = 0;
  let failed = 0;
  const rows = await peek(50);
  for (const row of rows) {
    try {
      const payload = JSON.parse(row.payload);
      const table = tableFor(row.entity);
      if (row.op === "insert" || row.op === "update") {
        const { error } = await supabase.from(table).upsert(payload);
        if (error) throw error;
      } else if (row.op === "delete") {
        const { error } = await supabase.from(table).delete().eq("id", row.entity_id);
        if (error) throw error;
      }
      await markDone(row.id);
      processed += 1;
    } catch (err) {
      failed += 1;
      await markFailed(row.id, err instanceof Error ? err.message : String(err));
    }
  }
  return { processed, failed };
}

function tableFor(entity: string): string {
  switch (entity) {
    case "lead":
      return "leads";
    case "lead_activity":
      return "lead_activities";
    case "task":
      return "tasks";
    case "photo":
      return "photos";
    default:
      throw new Error(`Unknown entity: ${entity}`);
  }
}
