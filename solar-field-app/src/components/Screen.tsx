import { SafeAreaView } from "react-native-safe-area-context";
import type { ReactNode } from "react";
import { View } from "react-native";

export function Screen({ children }: { children: ReactNode }) {
  return (
    <SafeAreaView className="flex-1 bg-white" edges={["top"]}>
      <View className="flex-1">{children}</View>
    </SafeAreaView>
  );
}
