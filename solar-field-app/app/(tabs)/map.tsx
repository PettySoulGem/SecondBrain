import { LeadMap } from "@/features/map/LeadMap";
import { useLeads } from "@/stores/leads";
import { View } from "react-native";

export default function MapTab() {
  const leads = useLeads((s) => s.leads);
  return (
    <View className="flex-1">
      <LeadMap leads={leads} />
    </View>
  );
}
