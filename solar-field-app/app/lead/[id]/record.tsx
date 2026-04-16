import { Screen } from "@/components/Screen";
import { Stack } from "expo-router";
import { Text, View } from "react-native";

// Phase 2 stub. Phase 2 will wire expo-av recording, chunked upload to
// Supabase Storage (bucket: lead-audio), and call the transcription provider.
// Consent flow should live on this screen, not in a modal.
export default function RecordScreen() {
  return (
    <Screen>
      <Stack.Screen options={{ title: "Voice note" }} />
      <View className="flex-1 items-center justify-center px-6">
        <Text className="text-2xl font-bold mb-2">Voice notes — coming in Phase 2</Text>
        <Text className="text-neutral-500 text-center">
          Default workflow will be post-conversation voice notes. Live conversation recording
          will be opt-in and consent-gated per lead.
        </Text>
      </View>
    </Screen>
  );
}
