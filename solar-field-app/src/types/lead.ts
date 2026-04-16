export type LeadDisposition =
  | "unvisited"
  | "no_answer"
  | "contacted"
  | "appointment_set"
  | "not_interested"
  | "bad_fit";

export type HomeownerStatus = "owner" | "renter" | "unknown";

export type InterestLevel = "cold" | "warm" | "hot";

export interface Lead {
  id: string;
  assignedUserId: string;
  firstName: string | null;
  lastName: string | null;
  address: string;
  lat: number;
  lng: number;
  phone: string | null;
  email: string | null;
  homeownerStatus: HomeownerStatus;
  utilityCompany: string | null;
  disposition: LeadDisposition;
  interestLevel: InterestLevel | null;
  appointmentAt: string | null;
  notes: string | null;
  shadeNotes: string | null;
  lastContactAt: string | null;
  createdAt: string;
  updatedAt: string;
}

export const DISPOSITION_LABEL: Record<LeadDisposition, string> = {
  unvisited: "Unvisited",
  no_answer: "No answer",
  contacted: "Contacted",
  appointment_set: "Appointment set",
  not_interested: "Not interested",
  bad_fit: "Bad fit",
};

export const DISPOSITION_COLOR: Record<LeadDisposition, string> = {
  unvisited: "#6B7280",
  no_answer: "#F59E0B",
  contacted: "#3B82F6",
  appointment_set: "#10B981",
  not_interested: "#EF4444",
  bad_fit: "#4B5563",
};

export function leadFullName(lead: Pick<Lead, "firstName" | "lastName">): string {
  const parts = [lead.firstName, lead.lastName].filter(Boolean);
  return parts.length > 0 ? parts.join(" ") : "Unknown resident";
}
