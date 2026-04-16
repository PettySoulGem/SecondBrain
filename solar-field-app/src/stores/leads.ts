import { MOCK_LEADS } from "@/data/mockLeads";
import type { Lead, LeadDisposition } from "@/types/lead";
import { create } from "zustand";

interface LeadsState {
  leads: Lead[];
  loading: boolean;
  load: () => Promise<void>;
  getById: (id: string) => Lead | undefined;
  updateDisposition: (id: string, disposition: LeadDisposition) => void;
  updateNotes: (id: string, notes: string) => void;
  addLead: (lead: Lead) => void;
}

// Phase 1 uses in-memory mock data + a seeded demo list. The repository
// layer in src/db/ is wired for offline writes but the UI reads from this
// store to keep the scaffold runnable before a Supabase project is attached.
export const useLeads = create<LeadsState>((set, get) => ({
  leads: [],
  loading: false,
  async load() {
    set({ loading: true });
    set({ leads: MOCK_LEADS, loading: false });
  },
  getById(id) {
    return get().leads.find((l) => l.id === id);
  },
  updateDisposition(id, disposition) {
    set((s) => ({
      leads: s.leads.map((l) =>
        l.id === id
          ? { ...l, disposition, lastContactAt: new Date().toISOString(), updatedAt: new Date().toISOString() }
          : l,
      ),
    }));
  },
  updateNotes(id, notes) {
    set((s) => ({
      leads: s.leads.map((l) =>
        l.id === id ? { ...l, notes, updatedAt: new Date().toISOString() } : l,
      ),
    }));
  },
  addLead(lead) {
    set((s) => ({ leads: [lead, ...s.leads] }));
  },
}));
