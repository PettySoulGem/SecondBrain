import { Button } from "@/components/Button";
import { DispositionPill } from "@/components/DispositionPill";
import { Screen } from "@/components/Screen";
import { DispositionSheet } from "@/features/leads/DispositionSheet";
import { useLeads } from "@/stores/leads";
import { useTasks } from "@/stores/tasks";
import { leadFullName } from "@/types/lead";
import { format } from "date-fns";
import { Link, Stack, useLocalSearchParams, useRouter } from "expo-router";
import { useMemo, useState } from "react";
import { Alert, Pressable, ScrollView, Text, TextInput, View } from "react-native";

export default function LeadDetailScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const lead = useLeads((s) => s.getById(id!));
  const updateDisposition = useLeads((s) => s.updateDisposition);
  const updateNotes = useLeads((s) => s.updateNotes);
  const addTask = useTasks((s) => s.add);
  const tasks = useTasks((s) => s.byLead(id!));
  const router = useRouter();

  const [sheetOpen, setSheetOpen] = useState(false);
  const [notesDraft, setNotesDraft] = useState(lead?.notes ?? "");

  const appointmentLabel = useMemo(
    () => (lead?.appointmentAt ? format(new Date(lead.appointmentAt), "EEE MMM d, h:mm a") : null),
    [lead?.appointmentAt],
  );

  if (!lead) {
    return (
      <Screen>
        <View className="flex-1 items-center justify-center px-6">
          <Text className="text-neutral-500">Lead not found.</Text>
        </View>
      </Screen>
    );
  }

  const onQuickFollowUp = () => {
    const dueAt = new Date(Date.now() + 24 * 3600 * 1000).toISOString();
    addTask({
      id: `task-${Date.now()}`,
      leadId: lead.id,
      assignedUserId: lead.assignedUserId,
      title: `Follow up with ${leadFullName(lead)}`,
      dueAt,
      status: "open",
      createdAt: new Date().toISOString(),
    });
    Alert.alert("Follow-up added", "Due tomorrow. See it in the Tasks tab.");
  };

  return (
    <>
      <Stack.Screen options={{ title: leadFullName(lead) }} />
      <Screen>
        <ScrollView className="flex-1" contentContainerStyle={{ paddingBottom: 120 }}>
          <View className="px-4 pt-3 pb-5">
            <Text className="text-2xl font-bold">{leadFullName(lead)}</Text>
            <Text className="text-neutral-500 mt-1">{lead.address}</Text>
            <View className="mt-3">
              <DispositionPill value={lead.disposition} />
            </View>
          </View>

          <Section title="Contact">
            <Row label="Phone" value={lead.phone ?? "—"} />
            <Row label="Email" value={lead.email ?? "—"} />
            <Row label="Utility" value={lead.utilityCompany ?? "—"} />
            <Row label="Homeowner" value={lead.homeownerStatus} />
            {appointmentLabel && <Row label="Appointment" value={appointmentLabel} />}
          </Section>

          <Section title="Notes">
            <TextInput
              multiline
              value={notesDraft}
              onChangeText={setNotesDraft}
              onBlur={() => updateNotes(lead.id, notesDraft)}
              placeholder="Add a note…"
              className="min-h-[96px] border border-neutral-200 rounded-xl px-3 py-2 text-base"
            />
          </Section>

          <Section title="Follow-ups">
            {tasks.length === 0 ? (
              <Text className="text-neutral-500">No follow-ups yet.</Text>
            ) : (
              tasks.map((t) => (
                <View key={t.id} className="flex-row justify-between py-2">
                  <Text className="flex-1 pr-3">{t.title}</Text>
                  <Text className="text-neutral-400 text-xs">
                    {t.dueAt ? format(new Date(t.dueAt), "MMM d") : ""}
                  </Text>
                </View>
              ))
            )}
            <View className="h-3" />
            <Button title="Add 24h follow-up" variant="secondary" onPress={onQuickFollowUp} />
          </Section>

          <Section title="Advanced (Phase 2/3 stubs)">
            <Link href={{ pathname: "/lead/[id]/sun", params: { id: lead.id } }} asChild>
              <Pressable className="py-3 border-b border-neutral-100">
                <Text className="text-base">☀️  Sun View</Text>
              </Pressable>
            </Link>
            <Link href={{ pathname: "/lead/[id]/record", params: { id: lead.id } }} asChild>
              <Pressable className="py-3">
                <Text className="text-base">🎙️  Voice note</Text>
              </Pressable>
            </Link>
          </Section>
        </ScrollView>

        <View className="absolute bottom-0 left-0 right-0 bg-white border-t border-neutral-200 px-4 py-3 flex-row gap-2">
          <View className="flex-1">
            <Button title="Disposition" onPress={() => setSheetOpen(true)} />
          </View>
          <View className="flex-1">
            <Button
              title="Sun View"
              variant="secondary"
              onPress={() =>
                router.push({ pathname: "/lead/[id]/sun", params: { id: lead.id } })
              }
            />
          </View>
        </View>

        <DispositionSheet
          visible={sheetOpen}
          onClose={() => setSheetOpen(false)}
          onSelect={(d) => updateDisposition(lead.id, d)}
        />
      </Screen>
    </>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <View className="px-4 pb-5">
      <Text className="text-xs font-semibold uppercase text-neutral-500 mb-2">{title}</Text>
      {children}
    </View>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <View className="flex-row justify-between py-2 border-b border-neutral-100">
      <Text className="text-neutral-500">{label}</Text>
      <Text className="text-neutral-900">{value}</Text>
    </View>
  );
}
