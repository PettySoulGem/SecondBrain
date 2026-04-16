import { Screen } from "@/components/Screen";
import { getSunSnapshot } from "@/services/sun";
import { useLeads } from "@/stores/leads";
import { format } from "date-fns";
import { Stack, useLocalSearchParams } from "expo-router";
import { useMemo } from "react";
import { Text, View } from "react-native";

// Phase 3 stub. Shows sunrise/sunset/solar-noon and current azimuth for the
// lead's coordinates. Compass dial + sun-path arc render will replace this.
export default function SunViewScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const lead = useLeads((s) => s.getById(id!));

  const snapshot = useMemo(
    () => (lead ? getSunSnapshot(new Date(), lead.lat, lead.lng) : null),
    [lead],
  );

  if (!lead || !snapshot) {
    return (
      <Screen>
        <Stack.Screen options={{ title: "Sun View" }} />
        <View className="flex-1 items-center justify-center px-6">
          <Text className="text-neutral-500">Lead not found.</Text>
        </View>
      </Screen>
    );
  }

  return (
    <Screen>
      <Stack.Screen options={{ title: "Sun View" }} />
      <View className="px-4 pt-3">
        <Text className="text-2xl font-bold">Sun View</Text>
        <Text className="text-neutral-500 mt-1">{lead.address}</Text>

        <View className="mt-6 bg-neutral-50 rounded-2xl p-4">
          <Row label="Sunrise" value={format(snapshot.sunrise, "h:mm a")} />
          <Row label="Solar noon" value={format(snapshot.solarNoon, "h:mm a")} />
          <Row label="Sunset" value={format(snapshot.sunset, "h:mm a")} />
          <Row label="Sun azimuth" value={`${snapshot.azimuthDeg.toFixed(0)}°`} />
          <Row label="Sun altitude" value={`${snapshot.altitudeDeg.toFixed(0)}°`} />
        </View>

        <Text className="text-neutral-400 text-xs mt-6">
          Phase 3 will replace this list with a compass dial and sun-path arc.
        </Text>
      </View>
    </Screen>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <View className="flex-row justify-between py-2">
      <Text className="text-neutral-500">{label}</Text>
      <Text className="text-neutral-900 font-semibold">{value}</Text>
    </View>
  );
}
