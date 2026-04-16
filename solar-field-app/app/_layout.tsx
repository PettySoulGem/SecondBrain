import { useAuth } from "@/stores/auth";
import { useLeads } from "@/stores/leads";
import { Stack, useRouter, useSegments } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { useEffect } from "react";
import { GestureHandlerRootView } from "react-native-gesture-handler";
import { SafeAreaProvider } from "react-native-safe-area-context";
import "../global.css";

export default function RootLayout() {
  const initialize = useAuth((s) => s.initialize);
  const loadLeads = useLeads((s) => s.load);

  useEffect(() => {
    initialize();
    loadLeads();
  }, [initialize, loadLeads]);

  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <SafeAreaProvider>
        <AuthGate />
        <StatusBar style="dark" />
      </SafeAreaProvider>
    </GestureHandlerRootView>
  );
}

function AuthGate() {
  const session = useAuth((s) => s.session);
  const loading = useAuth((s) => s.loading);
  const segments = useSegments();
  const router = useRouter();

  useEffect(() => {
    if (loading) return;
    const inAuthGroup = segments[0] === "(auth)";
    if (!session && !inAuthGroup) {
      router.replace("/(auth)/login");
    } else if (session && inAuthGroup) {
      router.replace("/(tabs)/map");
    }
  }, [loading, session, segments, router]);

  return <Stack screenOptions={{ headerShown: false }} />;
}
