export type Rank = 'S' | 'A' | 'B' | 'C';

export type SleepRecord = {
  id: string;
  date: string;
  sleepAt: string;
  wakeAt: string;
  hours: number;
  mood?: 'refresh' | 'normal' | 'tired';
  rank: Rank;
};

export type GardenState = {
  theme: string;
  day: number;
  cycleDays: number;
  rankHistory: Rank[];
  generationState: 'idle' | 'generating';
  cycleCompleted: boolean;
};

export type Snapshot = {
  id: string;
  createdAt: string;
  theme: string;
  day: number;
  rankHistory: Rank[];
  imageDay: number;
  note: string;
};

type CycleStep = {
  rank: Rank;
  hours: number;
  mood: SleepRecord['mood'];
};

const now = new Date();
const initialDay = 0;

export const cycleSteps: CycleStep[] = [
  { rank: 'S', hours: 8.2, mood: 'refresh' },
  { rank: 'B', hours: 6.6, mood: 'normal' },
  { rank: 'A', hours: 7.4, mood: 'refresh' },
  { rank: 'B', hours: 6.8, mood: 'normal' },
  { rank: 'C', hours: 5.9, mood: 'tired' },
  { rank: 'A', hours: 7.1, mood: 'normal' },
  { rank: 'B', hours: 6.7, mood: 'normal' },
];

export const cycleRanks = cycleSteps.map((step) => step.rank);

const repeatIndex = (index: number, length: number) => ((index % length) + length) % length;

const dayText = (d: Date) =>
  `${d.getFullYear()}/${String(d.getMonth() + 1).padStart(2, '0')}/${String(d.getDate()).padStart(2, '0')}`;

const timeText = (d: Date) => `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;

const createRecordFromOffset = (id: string, daysAgo: number, step: CycleStep) => {
  const wake = new Date(now);
  wake.setDate(now.getDate() - daysAgo);
  wake.setHours(6, 30 + ((daysAgo % 4) * 10), 0, 0);

  const sleep = new Date(wake);
  sleep.setHours(wake.getHours() - Math.floor(step.hours), wake.getMinutes() - Math.round((step.hours % 1) * 60), 0, 0);

  return {
    id,
    date: dayText(wake),
    sleepAt: timeText(sleep),
    wakeAt: timeText(wake),
    hours: step.hours,
    rank: step.rank,
    mood: step.mood,
  } satisfies SleepRecord;
};

export const initialRecords: SleepRecord[] = Array.from({ length: 28 }, (_, index) => {
  const sequenceIndex = repeatIndex(initialDay - 1 - index, cycleSteps.length);
  const step = cycleSteps[sequenceIndex];

  return createRecordFromOffset(`rec-${String(index + 1).padStart(3, '0')}`, index, step);
});

export const initialGarden: GardenState = {
  theme: '真夜中の庭',
  day: initialDay,
  cycleDays: cycleSteps.length,
  rankHistory: cycleRanks.slice(0, initialDay),
  generationState: 'idle',
  cycleCompleted: false,
};

export const initialSnapshots: Snapshot[] = [];

const toRankScore = (rank: Rank) => {
  if (rank === 'S') return 4;
  if (rank === 'A') return 3;
  if (rank === 'B') return 2;
  return 1;
};

const toRankLabel = (score: number): Rank => {
  if (score >= 3.6) return 'S';
  if (score >= 2.8) return 'A';
  if (score >= 2.0) return 'B';
  return 'C';
};

export const buildWeeklyTrend = (records: SleepRecord[]) => {
  const labels = ['月', '火', '水', '木', '金', '土', '日'];
  const picked = records.slice(0, 7).reverse();

  return labels.map((label, index) => {
    const record = picked[index] ?? picked[picked.length - 1];

    return {
      label,
      hours: record?.hours ?? 0,
      rank: record?.rank ?? 'C',
    };
  });
};

export const buildMonthlyTrend = (records: SleepRecord[]) => {
  const monthRecords = records.slice(0, 28);
  const chunks = [
    monthRecords.slice(0, 7),
    monthRecords.slice(7, 14),
    monthRecords.slice(14, 21),
    monthRecords.slice(21, 28),
  ];

  return chunks.map((chunk, index) => {
    if (chunk.length === 0) {
      return { label: `${index + 1}週`, avgHours: 0, avgRank: 'C' as Rank };
    }

    const avgHours = chunk.reduce((sum, item) => sum + item.hours, 0) / chunk.length;
    const avgScore = chunk.reduce((sum, item) => sum + toRankScore(item.rank), 0) / chunk.length;

    return {
      label: `${index + 1}週`,
      avgHours: Number(avgHours.toFixed(1)),
      avgRank: toRankLabel(avgScore),
    };
  });
};

const buildRecordFromStep = (step: CycleStep): SleepRecord => {
  const wake = new Date();
  wake.setHours(6, 40, 0, 0);

  const sleep = new Date(wake);
  sleep.setHours(wake.getHours() - Math.floor(step.hours), wake.getMinutes() - Math.round((step.hours % 1) * 60), 0, 0);

  return {
    id: `rec-${Date.now()}`,
    date: dayText(wake),
    sleepAt: timeText(sleep),
    wakeAt: timeText(wake),
    hours: step.hours,
    rank: step.rank,
    mood: step.mood,
  };
};

export const generateNextSleepRecord = (garden: GardenState): SleepRecord => {
  const restartCycle = garden.cycleCompleted || garden.day >= garden.cycleDays;
  const nextDay = restartCycle ? 1 : garden.day + 1;
  const step = cycleSteps[nextDay - 1];

  return buildRecordFromStep(step);
};

export const evolveGarden = (garden: GardenState): GardenState => {
  const restartCycle = garden.cycleCompleted || garden.day >= garden.cycleDays;
  const nextDay = restartCycle ? 1 : garden.day + 1;
  const nextRank = cycleRanks[nextDay - 1];
  const rankHistory = restartCycle ? [nextRank] : [...garden.rankHistory, nextRank];

  return {
    ...garden,
    day: nextDay,
    rankHistory,
    generationState: 'idle',
    cycleCompleted: nextDay === garden.cycleDays,
  };
};

export const createSnapshot = (garden: GardenState): Snapshot => ({
  id: `snap-${Date.now()}`,
  createdAt: dayText(new Date()),
  theme: garden.theme,
  day: garden.day,
  rankHistory: [...garden.rankHistory],
  imageDay: garden.day,
  note: '7日間育てた庭をライブラリに保存しました。',
});

export const moodLabel = (mood: SleepRecord['mood']): string => {
  if (mood === 'refresh') return 'すっきり';
  if (mood === 'normal') return 'ふつう';
  if (mood === 'tired') return '疲れ気味';
  return '未設定';
};
