import Constants from "expo-constants";

export const mapboxAccessToken =
  process.env.EXPO_PUBLIC_MAPBOX_ACCESS_TOKEN ??
  (Constants.expoConfig?.extra?.mapboxAccessToken as string | undefined) ??
  "";

export const DEFAULT_MAP_CENTER: [number, number] = [-97.7431, 30.2672]; // Austin
export const DEFAULT_MAP_ZOOM = 13;
