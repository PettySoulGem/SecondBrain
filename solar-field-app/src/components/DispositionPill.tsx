import { DISPOSITION_COLOR, DISPOSITION_LABEL, type LeadDisposition } from "@/types/lead";
import { Text, View } from "react-native";

export function DispositionPill({ value }: { value: LeadDisposition }) {
  return (
    <View
      className="px-3 py-1 rounded-full self-start"
      style={{ backgroundColor: `${DISPOSITION_COLOR[value]}20` }}
    >
      <Text className="font-semibold text-xs" style={{ color: DISPOSITION_COLOR[value] }}>
        {DISPOSITION_LABEL[value]}
      </Text>
    </View>
  );
}
