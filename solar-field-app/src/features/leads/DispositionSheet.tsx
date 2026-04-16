import { DISPOSITION_COLOR, DISPOSITION_LABEL, type LeadDisposition } from "@/types/lead";
import { Modal, Pressable, Text, View } from "react-native";

const ORDER: LeadDisposition[] = [
  "contacted",
  "appointment_set",
  "no_answer",
  "not_interested",
  "bad_fit",
  "unvisited",
];

interface Props {
  visible: boolean;
  onClose: () => void;
  onSelect: (disposition: LeadDisposition) => void;
}

export function DispositionSheet({ visible, onClose, onSelect }: Props) {
  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
      <Pressable className="flex-1 bg-black/40" onPress={onClose}>
        <Pressable className="mt-auto bg-white rounded-t-3xl p-4">
          <Text className="text-lg font-bold mb-2">Set disposition</Text>
          {ORDER.map((d) => (
            <Pressable
              key={d}
              onPress={() => {
                onSelect(d);
                onClose();
              }}
              className="flex-row items-center py-4 border-b border-neutral-100"
            >
              <View
                className="w-3 h-3 rounded-full mr-3"
                style={{ backgroundColor: DISPOSITION_COLOR[d] }}
              />
              <Text className="text-base">{DISPOSITION_LABEL[d]}</Text>
            </Pressable>
          ))}
        </Pressable>
      </Pressable>
    </Modal>
  );
}
