import { NativeModules, Platform } from 'react-native';
import { normalizePersistedWidgetState, type PersistedWidgetState } from './widgetState';

type NativeSlumberGardenWidgetModule = {
  getState: () => Promise<string | null>;
  setState: (stateJson: string) => Promise<void>;
};

const nativeWidgetModule: NativeSlumberGardenWidgetModule | null =
  Platform.OS === 'android' && NativeModules.SlumberGardenWidget
    ? (NativeModules.SlumberGardenWidget as NativeSlumberGardenWidgetModule)
    : null;

export const widgetBridgeAvailable = Boolean(nativeWidgetModule);

export const loadPersistedWidgetState = async (): Promise<PersistedWidgetState | null> => {
  if (!nativeWidgetModule) return null;

  const rawState = await nativeWidgetModule.getState();
  if (!rawState) return null;

  try {
    return normalizePersistedWidgetState(JSON.parse(rawState));
  } catch (error) {
    console.warn('Failed to parse widget state:', error);
    return null;
  }
};

export const persistWidgetState = async (state: PersistedWidgetState) => {
  if (!nativeWidgetModule) return;
  await nativeWidgetModule.setState(JSON.stringify(state));
};
