import { Button } from "@/components/Button";
import { Screen } from "@/components/Screen";
import { isSupabaseConfigured } from "@/services/supabase";
import { useAuth } from "@/stores/auth";
import { useRouter } from "expo-router";
import { useState } from "react";
import { Alert, Text, TextInput, View } from "react-native";

export default function LoginScreen() {
  const signIn = useAuth((s) => s.signIn);
  const signUp = useAuth((s) => s.signUp);
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (mode: "signin" | "signup") => {
    if (!isSupabaseConfigured) {
      // Bypass auth in scaffold-only mode so the rest of the app is navigable.
      router.replace("/(tabs)/map");
      return;
    }
    try {
      setBusy(true);
      if (mode === "signin") await signIn(email, password);
      else await signUp(email, password);
    } catch (err) {
      Alert.alert("Auth error", err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Screen>
      <View className="flex-1 px-6 justify-center">
        <Text className="text-3xl font-bold mb-2">Solar Field</Text>
        <Text className="text-neutral-500 mb-8">Sign in to start canvassing.</Text>

        <TextInput
          placeholder="Email"
          autoCapitalize="none"
          keyboardType="email-address"
          value={email}
          onChangeText={setEmail}
          className="border border-neutral-200 rounded-xl px-4 py-3 mb-3 text-base"
        />
        <TextInput
          placeholder="Password"
          secureTextEntry
          value={password}
          onChangeText={setPassword}
          className="border border-neutral-200 rounded-xl px-4 py-3 mb-6 text-base"
        />

        <Button
          title={busy ? "Signing in…" : "Sign in"}
          onPress={() => submit("signin")}
          disabled={busy}
        />
        <View className="h-3" />
        <Button
          title="Create account"
          variant="secondary"
          onPress={() => submit("signup")}
          disabled={busy}
        />

        {!isSupabaseConfigured && (
          <Text className="text-neutral-400 text-xs text-center mt-6">
            Supabase is not configured. Tap Sign in to explore the app with mock data.
          </Text>
        )}
      </View>
    </Screen>
  );
}
