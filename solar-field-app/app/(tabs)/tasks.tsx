import { Screen } from "@/components/Screen";
import { useLeads } from "@/stores/leads";
import { useTasks } from "@/stores/tasks";
import { format } from "date-fns";
import { Link } from "expo-router";
import { FlatList, Pressable, Text, View } from "react-native";

export default function TasksTab() {
  const tasks = useTasks((s) => s.tasks);
  const setStatus = useTasks((s) => s.setStatus);
  const leads = useLeads((s) => s.leads);

  return (
    <Screen>
      <View className="px-4 pt-2 pb-3">
        <Text className="text-2xl font-bold">Follow-ups</Text>
        <Text className="text-neutral-500 mt-0.5">
          {tasks.filter((t) => t.status === "open").length} open
        </Text>
      </View>
      <FlatList
        data={tasks}
        keyExtractor={(t) => t.id}
        ListEmptyComponent={
          <View className="px-4 py-12 items-center">
            <Text className="text-neutral-500">
              No follow-ups yet. Create one from a lead page.
            </Text>
          </View>
        }
        renderItem={({ item }) => {
          const lead = leads.find((l) => l.id === item.leadId);
          const body = (
            <View className="flex-row items-center justify-between">
              <View className="flex-1 pr-3">
                <Text className="font-semibold text-base">{item.title}</Text>
                {lead && (
                  <Text className="text-neutral-500 text-sm mt-0.5">{lead.address}</Text>
                )}
                {item.dueAt && (
                  <Text className="text-neutral-400 text-xs mt-1">
                    Due {format(new Date(item.dueAt), "MMM d, h:mm a")}
                  </Text>
                )}
              </View>
              <Pressable
                onPress={() =>
                  setStatus(item.id, item.status === "done" ? "open" : "done")
                }
                className={`px-3 py-2 rounded-full ${
                  item.status === "done" ? "bg-status-appointment" : "bg-neutral-200"
                }`}
              >
                <Text
                  className={`text-xs font-semibold ${
                    item.status === "done" ? "text-white" : "text-neutral-700"
                  }`}
                >
                  {item.status === "done" ? "Done" : "Mark done"}
                </Text>
              </Pressable>
            </View>
          );
          if (item.leadId) {
            return (
              <Link href={{ pathname: "/lead/[id]", params: { id: item.leadId } }} asChild>
                <Pressable className="px-4 py-4 border-b border-neutral-100 active:bg-neutral-50">
                  {body}
                </Pressable>
              </Link>
            );
          }
          return <View className="px-4 py-4 border-b border-neutral-100">{body}</View>;
        }}
      />
    </Screen>
  );
}
