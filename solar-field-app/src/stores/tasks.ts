import type { Task, TaskStatus } from "@/types/task";
import { create } from "zustand";

interface TasksState {
  tasks: Task[];
  add: (task: Task) => void;
  setStatus: (id: string, status: TaskStatus) => void;
  byLead: (leadId: string) => Task[];
}

export const useTasks = create<TasksState>((set, get) => ({
  tasks: [],
  add(task) {
    set((s) => ({ tasks: [task, ...s.tasks] }));
  },
  setStatus(id, status) {
    set((s) => ({
      tasks: s.tasks.map((t) => (t.id === id ? { ...t, status } : t)),
    }));
  },
  byLead(leadId) {
    return get().tasks.filter((t) => t.leadId === leadId);
  },
}));
