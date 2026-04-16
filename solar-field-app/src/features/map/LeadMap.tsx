import { DEFAULT_MAP_CENTER, DEFAULT_MAP_ZOOM, mapboxAccessToken } from "@/services/maps";
import { DISPOSITION_COLOR, leadFullName, type Lead } from "@/types/lead";
import Mapbox, { Camera, MapView, MarkerView } from "@rnmapbox/maps";
import { useRouter } from "expo-router";
import { useEffect } from "react";
import { Pressable, Text, View } from "react-native";

Mapbox.setAccessToken(mapboxAccessToken);

interface Props {
  leads: Lead[];
}

export function LeadMap({ leads }: Props) {
  const router = useRouter();

  useEffect(() => {
    if (!mapboxAccessToken) {
      console.warn("[map] Missing EXPO_PUBLIC_MAPBOX_ACCESS_TOKEN — map tiles will fail to load.");
    }
  }, []);

  const center =
    leads.length > 0 ? ([leads[0].lng, leads[0].lat] as [number, number]) : DEFAULT_MAP_CENTER;

  return (
    <MapView style={{ flex: 1 }} styleURL={Mapbox.StyleURL.Street}>
      <Camera centerCoordinate={center} zoomLevel={DEFAULT_MAP_ZOOM} />
      {leads.map((lead) => (
        <MarkerView key={lead.id} coordinate={[lead.lng, lead.lat]}>
          <Pressable
            onPress={() => router.push({ pathname: "/lead/[id]", params: { id: lead.id } })}
            className="items-center"
          >
            <View
              className="w-6 h-6 rounded-full border-2 border-white"
              style={{ backgroundColor: DISPOSITION_COLOR[lead.disposition] }}
            />
            <Text className="text-xs mt-0.5 bg-white/80 px-1 rounded">
              {leadFullName(lead)}
            </Text>
          </Pressable>
        </MarkerView>
      ))}
    </MapView>
  );
}
