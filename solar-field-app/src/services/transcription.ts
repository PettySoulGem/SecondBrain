// Phase 2 stub. Implementations: Deepgram, Whisper, AssemblyAI.
// Keeping an interface here so the screen wiring in Phase 2 is a matter of
// swapping one module, not rewriting the lead screen.

export interface TranscriptionResult {
  transcript: string;
  durationSeconds: number;
  language?: string;
}

export interface ConversationSummary {
  sentiment: "positive" | "neutral" | "negative";
  objections: string[];
  interestLevel: "cold" | "warm" | "hot";
  nextStep: string;
  suggestedFollowUpAt: string | null;
}

export interface TranscriptionProvider {
  transcribe(fileUri: string): Promise<TranscriptionResult>;
  summarize(transcript: string): Promise<ConversationSummary>;
}

export const transcriptionProvider: TranscriptionProvider = {
  async transcribe() {
    throw new Error("Transcription is not enabled in Phase 1.");
  },
  async summarize() {
    throw new Error("AI summary is not enabled in Phase 1.");
  },
};
