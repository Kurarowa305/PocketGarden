import {
  initialGarden,
  initialRecords,
  type GardenState,
  type Rank,
  type SleepRecord,
} from './data/mockData';

export type PersistedSleepPhase = 'awake' | 'sleeping';

export type PersistedInputMode = 'manual' | 'auto';

export type PersistedWidgetState = {
  garden: GardenState;
  records: SleepRecord[];
  sleepPhase: PersistedSleepPhase;
  status: string;
  inputMode: PersistedInputMode;
};

const rankValues: Rank[] = ['S', 'A', 'B', 'C'];
const moodValues = ['refresh', 'normal', 'tired'] as const;

export const initialPersistedWidgetState: PersistedWidgetState = {
  garden: initialGarden,
  records: initialRecords,
  sleepPhase: 'awake',
  status: '',
  inputMode: 'manual',
};

const isRank = (value: unknown): value is Rank => typeof value === 'string' && rankValues.includes(value as Rank);

const isMood = (value: unknown): value is SleepRecord['mood'] =>
  typeof value === 'string' && moodValues.includes(value as (typeof moodValues)[number]);

const normalizeGarden = (value: unknown): GardenState => {
  if (!value || typeof value !== 'object') return initialGarden;

  const candidate = value as Partial<GardenState>;
  const day = typeof candidate.day === 'number' && Number.isFinite(candidate.day) ? candidate.day : initialGarden.day;
  const cycleDays =
    typeof candidate.cycleDays === 'number' && Number.isFinite(candidate.cycleDays)
      ? candidate.cycleDays
      : initialGarden.cycleDays;
  const rankHistory = Array.isArray(candidate.rankHistory) ? candidate.rankHistory.filter(isRank) : initialGarden.rankHistory;

  return {
    theme: typeof candidate.theme === 'string' ? candidate.theme : initialGarden.theme,
    day,
    cycleDays,
    rankHistory,
    generationState: candidate.generationState === 'generating' ? 'generating' : 'idle',
    cycleCompleted: Boolean(candidate.cycleCompleted),
  };
};

const normalizeRecord = (value: unknown, fallback: SleepRecord): SleepRecord => {
  if (!value || typeof value !== 'object') return fallback;

  const candidate = value as Partial<SleepRecord>;

  return {
    id: typeof candidate.id === 'string' ? candidate.id : fallback.id,
    date: typeof candidate.date === 'string' ? candidate.date : fallback.date,
    sleepAt: typeof candidate.sleepAt === 'string' ? candidate.sleepAt : fallback.sleepAt,
    wakeAt: typeof candidate.wakeAt === 'string' ? candidate.wakeAt : fallback.wakeAt,
    hours: typeof candidate.hours === 'number' && Number.isFinite(candidate.hours) ? candidate.hours : fallback.hours,
    rank: isRank(candidate.rank) ? candidate.rank : fallback.rank,
    mood: isMood(candidate.mood) ? candidate.mood : fallback.mood,
  };
};

export const normalizePersistedWidgetState = (value: unknown): PersistedWidgetState => {
  if (!value || typeof value !== 'object') return initialPersistedWidgetState;

  const candidate = value as Partial<PersistedWidgetState>;
  const records =
    Array.isArray(candidate.records) && candidate.records.length > 0
      ? candidate.records.map((record, index) => normalizeRecord(record, initialRecords[index] ?? initialRecords[0]))
      : initialRecords;

  return {
    garden: normalizeGarden(candidate.garden),
    records,
    sleepPhase: candidate.sleepPhase === 'sleeping' ? 'sleeping' : 'awake',
    status: typeof candidate.status === 'string' ? candidate.status : '',
    inputMode: candidate.inputMode === 'auto' ? 'auto' : 'manual',
  };
};

export const toPersistedSleepPhase = (sleepPhase: 'awake' | 'sleeping' | 'revealing'): PersistedSleepPhase =>
  sleepPhase === 'sleeping' ? 'sleeping' : 'awake';
