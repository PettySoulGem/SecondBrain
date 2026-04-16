import { Screen } from "@/components/Screen";
import { LeadListItem } from "@/features/leads/LeadListItem";
import { useLeads } from "@/stores/leads";
import { FlatList, Text, View } from "react-native";

export default function LeadsTab() {
  const leads = useLeads((s) => s.leads);
  return (
    <Screen>
      <View className="px-4 pt-2 pb-3">
        <Text className="text-2xl font-bold">Leads</Text>
        <Text className="text-neutral-500 mt-0.5">{leads.length} in your territory</Text>
      </View>
      <FlatList
        data={leads}
        keyExtractor={(l) => l.id}
        renderItem={({ item }) => <LeadListItem lead={item} />}
      />
    </Screen>
  );
}
