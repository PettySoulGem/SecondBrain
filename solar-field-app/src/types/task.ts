export type TaskStatus = "open" | "done" | "cancelled";

export interface Task {
  id: string;
  leadId: string | null;
  assignedUserId: string;
  title: string;
  dueAt: string | null;
  status: TaskStatus;
  createdAt: string;
}
