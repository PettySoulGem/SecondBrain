import { DispositionPill } from "@/components/DispositionPill";
import { leadFullName, type Lead } from "@/types/lead";
import { Link } from "expo-router";
import { Pressable, Text, View } from "react-native";

export function LeadListItem({ lead }: { lead: Lead }) {
  return (
    <Link href={{ pathname: "/lead/[id]", params: { id: lead.id } }} asChild>
      <Pressable className="px-4 py-4 border-b border-neutral-100 active:bg-neutral-50">
        <View className="flex-row items-start justify-between">
          <View className="flex-1 pr-3">
            <Text className="font-semibold text-base">{leadFullName(lead)}</Text>
            <Text className="text-neutral-500 text-sm mt-0.5">{lead.address}</Text>
          </View>
          <DispositionPill value={lead.disposition} />
        </View>
      </Pressable>
    </Link>
  );
}
