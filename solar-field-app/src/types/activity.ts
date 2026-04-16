export type ActivityType =
  | "note"
  | "disposition_change"
  | "photo_added"
  | "task_created"
  | "call"
  | "knock";

export interface LeadActivity {
  id: string;
  leadId: string;
  userId: string;
  type: ActivityType;
  text: string | null;
  gpsLat: number | null;
  gpsLng: number | null;
  createdAt: string;
}
