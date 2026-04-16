import * as FileSystem from "expo-file-system";
import { supabase } from "./supabase";

export async function uploadLeadPhoto(
  leadId: string,
  localUri: string,
): Promise<{ path: string }> {
  const ext = localUri.split(".").pop() ?? "jpg";
  const path = `${leadId}/${Date.now()}.${ext}`;
  const fileInfo = await FileSystem.getInfoAsync(localUri);
  if (!fileInfo.exists) {
    throw new Error(`Photo file not found at ${localUri}`);
  }
  const body = await FileSystem.readAsStringAsync(localUri, {
    encoding: FileSystem.EncodingType.Base64,
  });
  const bytes = Uint8Array.from(atob(body), (c) => c.charCodeAt(0));
  const { error } = await supabase.storage
    .from("lead-photos")
    .upload(path, bytes, { contentType: `image/${ext}`, upsert: false });
  if (error) throw error;
  return { path };
}
