import { Button } from "@/components/Button";
import { Screen } from "@/components/Screen";
import { isSupabaseConfigured } from "@/services/supabase";
import { useAuth } from "@/stores/auth";
import { Text, View } from "react-native";

export default function SettingsTab() {
  const user = useAuth((s) => s.user);
  const signOut = useAuth((s) => s.signOut);

  return (
    <Screen>
      <View className="px-4 pt-2 pb-3">
        <Text className="text-2xl font-bold">Settings</Text>
      </View>
      <View className="px-4">
        <Text className="text-neutral-500 text-sm mb-1">Signed in as</Text>
        <Text className="text-base mb-6">{user?.email ?? "Mock session"}</Text>

        <Text className="text-neutral-500 text-sm mb-1">Backend</Text>
        <Text className="text-base mb-6">
          {isSupabaseConfigured ? "Supabase configured" : "Mock data only"}
        </Text>

        <Text className="text-neutral-500 text-sm mb-1">Recording consent</Text>
        <Text className="text-base mb-6">
          Voice notes after the conversation are the default. Live conversation recording is
          disabled in Phase 1.
        </Text>

        <Button title="Sign out" variant="secondary" onPress={signOut} />
      </View>
    </Screen>
  );
}
