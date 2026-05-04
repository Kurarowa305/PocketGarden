import {
  NotoSansJP_400Regular,
  NotoSansJP_500Medium,
  NotoSansJP_700Bold,
  useFonts as useNotoFonts,
} from '@expo-google-fonts/noto-sans-jp';
import {
  SpaceGrotesk_600SemiBold,
  SpaceGrotesk_700Bold,
  useFonts as useGroteskFonts,
} from '@expo-google-fonts/space-grotesk';
import { Ionicons } from '@expo/vector-icons';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { DefaultTheme, NavigationContainer, Theme as NavigationTheme } from '@react-navigation/native';
import { LinearGradient } from 'expo-linear-gradient';
import { StatusBar } from 'expo-status-bar';
import { useEffect, useMemo, useRef, useState } from 'react';
import {
  ActivityIndicator,
  AppState,
  Animated,
  Dimensions,
  Easing,
  ImageBackground,
  Modal,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
  type ImageSourcePropType,
  type ViewStyle,
} from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import {
  buildMonthlyTrend,
  buildWeeklyTrend,
  createSnapshot,
  cycleRanks,
  evolveGarden,
  generateNextSleepRecord,
  initialGarden,
  initialRecords,
  initialSnapshots,
  moodLabel,
  type GardenState,
  type Rank,
  type SleepRecord,
  type Snapshot,
} from './src/data/mockData';
import { fonts, palette, rankColorMap } from './src/theme';
import { loadPersistedWidgetState, persistWidgetState, widgetBridgeAvailable } from './src/widgetBridge';
import { initialPersistedWidgetState, toPersistedSleepPhase, type PersistedWidgetState } from './src/widgetState';

type RootTabParamList = {
  Home: undefined;
  Library: undefined;
  Log: undefined;
};

type LaunchPhase = 'animation' | 'done';

type SleepPhase = 'awake' | 'sleeping' | 'revealing';

type InputMode = 'manual' | 'auto';

type SettingsItem = {
  id: string;
  title: string;
  description?: string;
  icon: keyof typeof Ionicons.glyphMap;
  value?: string;
};

type SettingsSection = {
  title: string;
  items: SettingsItem[];
};

type GuideItem = {
  id: string;
  title: string;
  description: string;
  icon: keyof typeof Ionicons.glyphMap;
};

const Tab = createBottomTabNavigator<RootTabParamList>();
const { height: screenHeight } = Dimensions.get('window');

const appTheme: NavigationTheme = {
  ...DefaultTheme,
  colors: {
    ...DefaultTheme.colors,
    background: palette.bgStart,
    card: palette.card,
    primary: palette.primary,
    text: palette.text,
    border: palette.border,
    notification: palette.primary,
  },
};

const gardenImages: ImageSourcePropType[] = [
  require('./assets/day0.jpeg'),
  require('./assets/day1.jpeg'),
  require('./assets/day2.jpeg'),
  require('./assets/day3.jpeg'),
  require('./assets/day4.jpeg'),
  require('./assets/day5.jpeg'),
  require('./assets/day6.jpeg'),
  require('./assets/day7.jpeg'),
];

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

const getGardenImage = (day: number): ImageSourcePropType => {
  const safeDay = Math.max(0, Math.min(day, gardenImages.length - 1));
  return gardenImages[safeDay];
};

const rankStatusText = (rank: Rank): string => {
  if (rank === 'S') return '今夜の睡眠で庭が大きく育ちました。';
  if (rank === 'A') return '庭が気持ちよく整っています。';
  if (rank === 'B') return '穏やかに庭が育っています。';
  return '今夜は少し休息を増やしたい状態です。';
};

const gardenDayLabel = (day: number) => `${day}日目`;

const buildSettingsSections = (): SettingsSection[] => [
  {
    title: '使い方',
    items: [
      {
        id: 'health-sync',
        title: 'OS公式HealthKit / Health Connectとの連携',
        description: 'iPhone / Android の標準ヘルスデータと睡眠記録を連携します。',
        icon: 'heart-outline',
      },
      {
        id: 'push',
        title: 'プッシュ通知設定',
        description: '就寝・起床リマインダーやガーデン更新通知を調整できます。',
        icon: 'notifications-outline',
      },
    ],
  },
  {
    title: 'アカウント',
    items: [
      {
        id: 'subscription',
        title: 'サブスクリプション',
        description: 'プランの確認、購入、復元に進みます。',
        icon: 'card-outline',
      },
      {
        id: 'migration',
        title: 'データの引継ぎ',
        description: '機種変更時のバックアップと復元方法を確認できます。',
        icon: 'swap-horizontal-outline',
      },
    ],
  },
  {
    title: 'サポート',
    items: [
      {
        id: 'contact',
        title: '問い合わせ',
        description: '不具合報告やサポートへの連絡はこちらから。',
        icon: 'mail-outline',
      },
      {
        id: 'store',
        title: 'ストアページ',
        description: 'App Store / Google Play の掲載ページを開きます。',
        icon: 'storefront-outline',
      },
    ],
  },
  {
    title: '情報',
    items: [
      {
        id: 'version',
        title: 'バージョン',
        description: '現在のプロトタイプビルド情報です。',
        icon: 'information-circle-outline',
        value: '1.0.0',
      },
      {
        id: 'privacy',
        title: 'プライバシーポリシー',
        description: '個人情報と睡眠データの取り扱いを確認できます。',
        icon: 'document-text-outline',
      },
      {
        id: 'terms',
        title: '利用規約',
        description: 'サービス利用条件を確認できます。',
        icon: 'reader-outline',
      },
    ],
  },
];

const autoInputSteps: GuideItem[] = [
  {
    id: 'health-link',
    title: 'ヘルスデータと連携',
    description: 'HealthKit / Health Connect から睡眠時間を読み取ります。',
    icon: 'heart-outline',
  },
  {
    id: 'morning-sync',
    title: '朝に庭を更新',
    description: '起床後に取得した睡眠記録を使って、庭と履歴を自動で反映します。',
    icon: 'sunny-outline',
  },
  {
    id: 'manual-fallback',
    title: '手動記録も併用可能',
    description: '連携できない日でも、ホーム画面からそのまま手動入力に切り替えられます。',
    icon: 'create-outline',
  },
];

const AnimatedEntry = ({
  children,
  delay = 0,
  style,
}: {
  children: React.ReactNode;
  delay?: number;
  style?: ViewStyle;
}) => {
  const opacity = useRef(new Animated.Value(0)).current;
  const translateY = useRef(new Animated.Value(20)).current;

  useEffect(() => {
    Animated.parallel([
      Animated.timing(opacity, {
        toValue: 1,
        duration: 360,
        delay,
        useNativeDriver: true,
      }),
      Animated.spring(translateY, {
        toValue: 0,
        delay,
        damping: 16,
        mass: 0.9,
        stiffness: 150,
        useNativeDriver: true,
      }),
    ]).start();
  }, [delay, opacity, translateY]);

  return (
    <Animated.View
      style={[
        {
          opacity,
          transform: [{ translateY }],
        },
        style,
      ]}
    >
      {children}
    </Animated.View>
  );
};

const ScreenShell = ({
  title,
  children,
  headerRight,
  contentPaddingBottom = 120,
}: {
  title: string;
  children: React.ReactNode;
  headerRight?: React.ReactNode;
  contentPaddingBottom?: number;
}) => (
  <LinearGradient colors={[palette.bgStart, palette.bgEnd]} style={styles.screen}>
    <SafeAreaView style={styles.screenSafe} edges={['top', 'left', 'right']}>
      <ScrollView contentContainerStyle={[styles.scrollContent, { paddingBottom: contentPaddingBottom }]} showsVerticalScrollIndicator={false}>
        <AnimatedEntry>
          <View style={styles.headerWrap}>
            <Text style={styles.headerTitle}>{title}</Text>
            {headerRight ? <View style={styles.headerActionSlot}>{headerRight}</View> : null}
          </View>
        </AnimatedEntry>
        {children}
      </ScrollView>
    </SafeAreaView>
  </LinearGradient>
);

const HeaderIconButton = ({
  icon,
  onPress,
  accessibilityLabel,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  onPress: () => void;
  accessibilityLabel: string;
}) => (
  <Pressable
    accessibilityLabel={accessibilityLabel}
    accessibilityRole="button"
    hitSlop={8}
    onPress={onPress}
    style={styles.headerIconButton}
  >
    <Ionicons name={icon} size={18} color={palette.text} />
  </Pressable>
);

const RankBadge = ({ rank, compact = false }: { rank: Rank; compact?: boolean }) => (
  <View style={[styles.rankBadge, compact && styles.rankBadgeCompact, { backgroundColor: rankColorMap[rank] }]}>
    <Text style={[styles.rankBadgeText, compact && styles.rankBadgeTextCompact]}>{rank}</Text>
  </View>
);

const WeeklyChart = ({ data }: { data: Array<{ label: string; hours: number; rank: Rank }> }) => (
  <View style={styles.chartWrap}>
    {data.map((item) => (
      <View key={item.label} style={styles.chartColumn}>
        <View style={styles.chartBarTrack}>
          <View
            style={[
              styles.chartBar,
              {
                height: `${Math.max(8, (item.hours / 9) * 100)}%`,
                backgroundColor: rankColorMap[item.rank],
              },
            ]}
          />
        </View>
        <Text style={styles.chartValue}>{item.hours.toFixed(1)}</Text>
        <Text style={styles.chartLabel}>{item.label}</Text>
      </View>
    ))}
  </View>
);

const MonthlyTrend = ({ data }: { data: Array<{ label: string; avgHours: number; avgRank: Rank }> }) => (
  <View style={styles.monthlyWrap}>
    {data.map((item) => (
      <View key={item.label} style={styles.monthlyRow}>
        <Text style={styles.monthlyLabel}>{item.label}</Text>
        <View style={styles.monthlyTrack}>
          <View
            style={[
              styles.monthlyFill,
              {
                width: `${(item.avgHours / 9) * 100}%`,
                backgroundColor: rankColorMap[item.avgRank],
              },
            ]}
          />
        </View>
        <Text style={styles.monthlyValue}>{item.avgHours.toFixed(1)}時間</Text>
      </View>
    ))}
  </View>
);

const GardenCard = ({
  garden,
  sleepPhase,
  revealToken,
  compact = false,
  dayLabel,
  showRevealFeedback = true,
  onPressCard,
  cardAccessibilityLabel,
  floatingAction,
}: {
  garden: GardenState;
  sleepPhase: SleepPhase;
  revealToken: number;
  compact?: boolean;
  dayLabel?: string;
  showRevealFeedback?: boolean;
  onPressCard?: () => void;
  cardAccessibilityLabel?: string;
  floatingAction?: React.ReactNode;
}) => {
  const blackoutOpacity = useRef(new Animated.Value(0)).current;
  const growthPulse = useRef(new Animated.Value(0)).current;
  const revealScale = useRef(new Animated.Value(1)).current;
  const revealGlow = useRef(new Animated.Value(0)).current;
  const revealBadgeOpacity = useRef(new Animated.Value(0)).current;
  const growthLoop = useRef<Animated.CompositeAnimation | null>(null);

  useEffect(() => {
    growthLoop.current?.stop();

    if (sleepPhase === 'sleeping') {
      growthPulse.setValue(0);
      Animated.timing(blackoutOpacity, {
        toValue: 1,
        duration: 260,
        useNativeDriver: true,
      }).start();

      growthLoop.current = Animated.loop(
        Animated.sequence([
          Animated.timing(growthPulse, {
            toValue: 1,
            duration: 1100,
            useNativeDriver: true,
          }),
          Animated.timing(growthPulse, {
            toValue: 0,
            duration: 1100,
            useNativeDriver: true,
          }),
        ]),
      );

      growthLoop.current.start();
      return () => growthLoop.current?.stop();
    }

    growthPulse.setValue(0);
    Animated.timing(blackoutOpacity, {
      toValue: 0,
      duration: 360,
      useNativeDriver: true,
    }).start();

    return () => growthLoop.current?.stop();
  }, [blackoutOpacity, growthPulse, sleepPhase]);

  useEffect(() => {
    if (!revealToken) return;

    revealScale.setValue(0.96);
    revealGlow.setValue(0);
    revealBadgeOpacity.setValue(0);

    Animated.sequence([
      Animated.parallel([
        Animated.timing(revealGlow, {
          toValue: 1,
          duration: 220,
          useNativeDriver: true,
        }),
        Animated.spring(revealScale, {
          toValue: 1.04,
          damping: 14,
          mass: 0.85,
          stiffness: 200,
          useNativeDriver: true,
        }),
        Animated.timing(revealBadgeOpacity, {
          toValue: 1,
          duration: 260,
          useNativeDriver: true,
        }),
      ]),
      Animated.delay(360),
      Animated.parallel([
        Animated.spring(revealScale, {
          toValue: 1,
          damping: 14,
          mass: 0.9,
          stiffness: 150,
          useNativeDriver: true,
        }),
        Animated.timing(revealGlow, {
          toValue: 0,
          duration: 420,
          useNativeDriver: true,
        }),
        Animated.timing(revealBadgeOpacity, {
          toValue: 0,
          duration: 280,
          useNativeDriver: true,
        }),
      ]),
    ]).start();
  }, [revealBadgeOpacity, revealGlow, revealScale, revealToken]);

  const growthHaloScale = growthPulse.interpolate({
    inputRange: [0, 1],
    outputRange: [0.9, 1.22],
  });
  const growthHaloOpacity = growthPulse.interpolate({
    inputRange: [0, 1],
    outputRange: [0.16, 0.42],
  });
  const growthDotLift = growthPulse.interpolate({
    inputRange: [0, 1],
    outputRange: [0, -6],
  });
  const dotOneOpacity = growthPulse.interpolate({
    inputRange: [0, 0.34, 1],
    outputRange: [0.3, 1, 0.3],
  });
  const dotTwoOpacity = growthPulse.interpolate({
    inputRange: [0, 0.28, 0.72, 1],
    outputRange: [0.3, 0.3, 1, 0.3],
  });
  const dotThreeOpacity = growthPulse.interpolate({
    inputRange: [0, 0.58, 1],
    outputRange: [0.3, 0.3, 1],
  });
  const revealGlowScale = revealGlow.interpolate({
    inputRange: [0, 1],
    outputRange: [1, 1.08],
  });
  const revealBadgeTranslate = revealBadgeOpacity.interpolate({
    inputRange: [0, 1],
    outputRange: [14, 0],
  });

  return (
    <View style={[styles.gardenCard, compact && styles.gardenCardCompact]}>
      <Animated.View style={{ transform: [{ scale: revealScale }] }}>
        <ImageBackground
          source={getGardenImage(garden.day)}
          style={[styles.gardenImage, compact && styles.gardenImageCompact]}
          imageStyle={styles.gardenImageInner}
        >
          {onPressCard ? (
            <Pressable
              accessibilityLabel={cardAccessibilityLabel}
              accessibilityRole="button"
              onPress={onPressCard}
              style={StyleSheet.absoluteFill}
            />
          ) : null}

          {showRevealFeedback ? (
            <Animated.View
              pointerEvents="none"
              style={[
                styles.gardenRevealGlow,
                {
                  opacity: revealGlow,
                  transform: [{ scale: revealGlowScale }],
                },
              ]}
            />
          ) : null}

          {showRevealFeedback ? (
            <Animated.View
              pointerEvents="none"
              style={[
                styles.gardenRevealBadge,
                {
                  opacity: revealBadgeOpacity,
                  transform: [{ translateY: revealBadgeTranslate }],
                },
              ]}
            >
              <Ionicons name="sparkles" size={15} color={palette.bgStart} />
              <Text style={styles.gardenRevealBadgeText}>庭が育ちました</Text>
            </Animated.View>
          ) : null}

          <View style={[styles.gardenTopRow, compact && styles.gardenTopRowCompact]} pointerEvents="box-none">
            <View style={[styles.glassPill, compact && styles.glassPillCompact]} pointerEvents="none">
              <Text style={[styles.glassPillText, compact && styles.glassPillTextCompact]}>{dayLabel ?? gardenDayLabel(garden.day)}</Text>
            </View>
            {floatingAction ? <View style={styles.gardenTopActionSlot}>{floatingAction}</View> : null}
          </View>

          <View style={[styles.gardenOverlay, compact && styles.gardenOverlayCompact]} pointerEvents="none">
            <View style={[styles.sequenceRow, compact && styles.sequenceRowCompact]}>
              {cycleRanks.map((_, index) => {
                const active = index < garden.day;

                return (
                  <View
                    key={`segment-${index}`}
                    style={[
                      styles.sequenceChip,
                      compact && styles.sequenceChipCompact,
                      active ? styles.sequenceChipActive : styles.sequenceChipIdle,
                    ]}
                  />
                );
              })}
            </View>
          </View>

          <Animated.View pointerEvents="none" style={[styles.gardenSleepOverlay, { opacity: blackoutOpacity }]}>
            {sleepPhase === 'sleeping' ? (
              <View style={[styles.growthCore, compact && styles.growthCoreCompact]}>
                <Animated.View
                  style={[
                    styles.growthHalo,
                    compact && styles.growthHaloCompact,
                    {
                      opacity: growthHaloOpacity,
                      transform: [{ scale: growthHaloScale }],
                    },
                  ]}
                />
                <Text style={[styles.growthLabel, compact && styles.growthLabelCompact]}>成長中</Text>
                <Text style={[styles.growthDescription, compact && styles.growthDescriptionCompact]}>
                  朝になるまで、庭が静かに育っています。
                </Text>
                <View style={[styles.growthDotsRow, compact && styles.growthDotsRowCompact]}>
                  <Animated.View
                    style={[styles.growthDot, compact && styles.growthDotCompact, { opacity: dotOneOpacity, transform: [{ translateY: growthDotLift }] }]}
                  />
                  <Animated.View
                    style={[styles.growthDot, compact && styles.growthDotCompact, { opacity: dotTwoOpacity, transform: [{ translateY: growthDotLift }] }]}
                  />
                  <Animated.View
                    style={[styles.growthDot, compact && styles.growthDotCompact, { opacity: dotThreeOpacity, transform: [{ translateY: growthDotLift }] }]}
                  />
                </View>
              </View>
            ) : null}
          </Animated.View>
        </ImageBackground>
      </Animated.View>
    </View>
  );
};

const WidgetActionButton = ({
  sleepPhase,
  disabled,
  onSleepPress,
  onWakePress,
}: {
  sleepPhase: SleepPhase;
  disabled: boolean;
  onSleepPress: () => void;
  onWakePress: () => void;
}) => {
  const isWakeAction = sleepPhase === 'sleeping';
  const icon: keyof typeof Ionicons.glyphMap = isWakeAction ? 'sunny' : 'moon';

  return (
    <Pressable
      accessibilityRole="button"
      disabled={disabled}
      onPress={isWakeAction ? onWakePress : onSleepPress}
      style={({ pressed }) => [
        styles.widgetActionButton,
        isWakeAction ? styles.widgetActionButtonPrimary : styles.widgetActionButtonSecondary,
        disabled && styles.actionButtonDisabled,
        pressed && !disabled && styles.actionButtonPressed,
      ]}
    >
      <Ionicons name={icon} size={14} color={isWakeAction ? palette.bgStart : palette.text} />
      <Text style={isWakeAction ? styles.widgetActionPrimaryText : styles.widgetActionSecondaryText}>
        {isWakeAction ? 'おはよう' : 'おやすみ'}
      </Text>
    </Pressable>
  );
};

const ActionButton = ({
  icon,
  label,
  variant,
  pulseToken,
  disabled = false,
  onPress,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  label: string;
  variant: 'primary' | 'secondary';
  pulseToken: number;
  disabled?: boolean;
  onPress: () => void;
}) => {
  const scale = useRef(new Animated.Value(1)).current;
  const glow = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    if (!pulseToken) return;

    scale.setValue(1);
    glow.setValue(0);

    Animated.parallel([
      Animated.sequence([
        Animated.spring(scale, {
          toValue: 0.95,
          damping: 16,
          mass: 0.8,
          stiffness: 250,
          useNativeDriver: true,
        }),
        Animated.spring(scale, {
          toValue: 1.04,
          damping: 15,
          mass: 0.75,
          stiffness: 230,
          useNativeDriver: true,
        }),
        Animated.spring(scale, {
          toValue: 1,
          damping: 15,
          mass: 0.8,
          stiffness: 180,
          useNativeDriver: true,
        }),
      ]),
      Animated.sequence([
        Animated.timing(glow, {
          toValue: 1,
          duration: 120,
          useNativeDriver: true,
        }),
        Animated.timing(glow, {
          toValue: 0,
          duration: 360,
          useNativeDriver: true,
        }),
      ]),
    ]).start();
  }, [glow, pulseToken, scale]);

  const glowScale = glow.interpolate({
    inputRange: [0, 1],
    outputRange: [0.96, 1.08],
  });
  const isPrimary = variant === 'primary';

  return (
    <View style={styles.actionButtonWrap}>
      <Animated.View
        pointerEvents="none"
        style={[
          styles.actionButtonGlow,
          isPrimary ? styles.actionButtonGlowPrimary : styles.actionButtonGlowSecondary,
          {
            opacity: glow,
            transform: [{ scale: glowScale }],
          },
        ]}
      />

      <Animated.View style={styles.actionButtonInnerWrap}>
        <Animated.View style={[styles.actionButtonScaleWrap, { transform: [{ scale }] }]}>
          <Pressable
            disabled={disabled}
            onPress={onPress}
            style={({ pressed }) => [
              styles.actionButton,
              isPrimary ? styles.actionPrimary : styles.actionSecondary,
              disabled && styles.actionButtonDisabled,
              pressed && !disabled && styles.actionButtonPressed,
            ]}
          >
            <Ionicons name={icon} size={16} color={isPrimary ? palette.bgStart : palette.text} />
            <Text style={isPrimary ? styles.actionPrimaryText : styles.actionSecondaryText}>{label}</Text>
          </Pressable>
        </Animated.View>
      </Animated.View>
    </View>
  );
};

const ModeSwitchButton = ({
  icon,
  label,
  disabled = false,
  onPress,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  label: string;
  disabled?: boolean;
  onPress: () => void;
}) => (
  <Pressable
    disabled={disabled}
    onPress={onPress}
    style={({ pressed }) => [
      styles.modeSwitchButton,
      disabled && styles.modeSwitchButtonDisabled,
      pressed && !disabled && styles.modeSwitchButtonPressed,
    ]}
  >
    <Ionicons name={icon} size={14} color={palette.textMuted} />
    <Text style={styles.modeSwitchButtonText}>{label}</Text>
  </Pressable>
);

const ManualRecord = ({
  inputMode,
  isGenerating,
  isSleeping,
  status,
  sleepButtonPulse,
  wakeButtonPulse,
  onSleepPress,
  onWakePress,
}: {
  inputMode: InputMode;
  isGenerating: boolean;
  isSleeping: boolean;
  status: string;
  sleepButtonPulse: number;
  wakeButtonPulse: number;
  onSleepPress: () => void;
  onWakePress: () => void;
}) => (
  <View style={styles.manualSection}>
    {inputMode === 'manual' ? (
      <View style={styles.actionRow}>
        <ActionButton
          icon="moon"
          label="おやすみ"
          variant="secondary"
          pulseToken={sleepButtonPulse}
          disabled={isGenerating || isSleeping}
          onPress={onSleepPress}
        />
        <ActionButton
          icon="sunny"
          label="おはよう"
          variant="primary"
          pulseToken={wakeButtonPulse}
          disabled={isGenerating}
          onPress={onWakePress}
        />
      </View>
    ) : (
      <View style={styles.autoModeCard}>
        <View style={styles.autoModeBadge}>
          <View style={styles.autoModeIndicator} />
          <Text style={styles.autoModeBadgeText}>自動入力中</Text>
        </View>
        <Text style={styles.autoModeTitle}>次回の睡眠記録を自動で取り込みます</Text>
        <Text style={styles.autoModeDescription}>HealthKit / Health Connect の連携を使って、朝の庭更新を待っている状態です。</Text>
      </View>
    )}

    {status ? <Text style={styles.statusText}>{status}</Text> : null}
  </View>
);

const SettingsRow = ({
  item,
  isLast,
  onPress,
}: {
  item: SettingsItem;
  isLast: boolean;
  onPress?: () => void;
}) => {
  const rowContent = (
    <>
      <View style={styles.settingsIconWrap}>
        <Ionicons name={item.icon} size={18} color={palette.text} />
      </View>

      <View style={styles.settingsBody}>
        <Text style={styles.settingsTitle}>{item.title}</Text>
        {item.description ? <Text style={styles.settingsDescription}>{item.description}</Text> : null}
      </View>

      {item.value ? (
        <Text style={styles.settingsValue}>{item.value}</Text>
      ) : (
        <Ionicons name="chevron-forward" size={18} color={palette.textMuted} />
      )}
    </>
  );

  if (!onPress) {
    return <View style={[styles.settingsRow, !isLast && styles.settingsRowBorder]}>{rowContent}</View>;
  }

  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      style={({ pressed }) => [
        styles.settingsRow,
        !isLast && styles.settingsRowBorder,
        pressed && styles.settingsRowPressed,
      ]}
    >
      {rowContent}
    </Pressable>
  );
};

const GuideRow = ({ item, isLast }: { item: GuideItem; isLast: boolean }) => (
  <View style={[styles.guideRow, !isLast && styles.guideRowBorder]}>
    <View style={styles.guideIconWrap}>
      <Ionicons name={item.icon} size={18} color={palette.text} />
    </View>

    <View style={styles.guideBody}>
      <Text style={styles.guideTitle}>{item.title}</Text>
      <Text style={styles.guideDescription}>{item.description}</Text>
    </View>
  </View>
);

const SettingsScreen = ({
  onClose,
  onOpenAutoInput,
}: {
  onClose: () => void;
  onOpenAutoInput: () => void;
}) => {
  const settingsSections = buildSettingsSections();

  const getItemPressHandler = (itemId: string) => {
    if (itemId === 'health-sync') return onOpenAutoInput;
    return undefined;
  };

  return (
    <ScreenShell
      title="設定"
      headerRight={<HeaderIconButton icon="close" onPress={onClose} accessibilityLabel="設定を閉じる" />}
      contentPaddingBottom={36}
    >
      {settingsSections.map((section, index) => (
        <AnimatedEntry key={section.title} delay={70 + index * 70}>
          <View style={styles.settingsSection}>
            <Text style={styles.settingsSectionLabel}>{section.title}</Text>
            <View style={styles.card}>
              {section.items.map((item, itemIndex) => (
                <SettingsRow
                  key={item.id}
                  item={item}
                  isLast={itemIndex === section.items.length - 1}
                  onPress={getItemPressHandler(item.id)}
                />
              ))}
            </View>
          </View>
        </AnimatedEntry>
      ))}
    </ScreenShell>
  );
};

const AutoInputScreen = ({
  onClose,
  onConnect,
}: {
  onClose: () => void;
  onConnect: () => void;
}) => (
  <ScreenShell
    title="自動入力"
    headerRight={<HeaderIconButton icon="close" onPress={onClose} accessibilityLabel="自動入力を閉じる" />}
    contentPaddingBottom={36}
  >
    <AnimatedEntry delay={70}>
      <View style={styles.card}>
        <Text style={styles.sectionEyebrow}>ヘルスデータ連携</Text>
        <Text style={styles.sectionHeroTitle}>睡眠記録を毎朝自動で取り込む</Text>
        <Text style={styles.sectionHeroDescription}>
          HealthKit / Health Connect とつなぐと、起床後に睡眠記録と庭の更新をまとめて反映できます。
        </Text>
        <Pressable style={styles.primaryButton} onPress={onConnect}>
          <Text style={styles.primaryButtonText}>自動入力を設定する</Text>
        </Pressable>
      </View>
    </AnimatedEntry>

    <AnimatedEntry delay={140}>
      <View style={styles.card}>
        <Text style={styles.cardTitle}>連携後の流れ</Text>
        {autoInputSteps.map((item, index) => (
          <GuideRow key={item.id} item={item} isLast={index === autoInputSteps.length - 1} />
        ))}
      </View>
    </AnimatedEntry>

    <AnimatedEntry delay={210}>
      <View style={styles.inlineNote}>
        <Ionicons name="information-circle-outline" size={18} color={palette.textMuted} />
        <Text style={styles.inlineNoteText}>このプロトタイプでは、設定後にホーム画面の表示が自動入力モードへ切り替わります。</Text>
      </View>
    </AnimatedEntry>
  </ScreenShell>
);

const HomeScreen = ({
  garden,
  sleepPhase,
  revealToken,
  inputMode,
  isGenerating,
  status,
  sleepButtonPulse,
  wakeButtonPulse,
  onSleepPress,
  onWakePress,
  onOpenSettings,
  onOpenAutoInput,
  onSwitchToManualInput,
}: {
  garden: GardenState;
  sleepPhase: SleepPhase;
  revealToken: number;
  inputMode: InputMode;
  isGenerating: boolean;
  status: string;
  sleepButtonPulse: number;
  wakeButtonPulse: number;
  onSleepPress: () => void;
  onWakePress: () => void;
  onOpenSettings: () => void;
  onOpenAutoInput: () => void;
  onSwitchToManualInput: () => void;
}) => (
  <View style={styles.homeScreenRoot}>
    <ScreenShell
      title="Slumber Garden"
      headerRight={<HeaderIconButton icon="settings-outline" onPress={onOpenSettings} accessibilityLabel="設定を開く" />}
    >
      <AnimatedEntry delay={70}>
        <GardenCard garden={garden} sleepPhase={sleepPhase} revealToken={revealToken} />
      </AnimatedEntry>

      <AnimatedEntry delay={140}>
        <ManualRecord
          inputMode={inputMode}
          isGenerating={isGenerating}
          isSleeping={sleepPhase === 'sleeping'}
          status={status}
          sleepButtonPulse={sleepButtonPulse}
          wakeButtonPulse={wakeButtonPulse}
          onSleepPress={onSleepPress}
          onWakePress={onWakePress}
        />
      </AnimatedEntry>
    </ScreenShell>

    <View style={styles.homeFloatingSwitchWrap} pointerEvents="box-none">
      <ModeSwitchButton
        icon={inputMode === 'manual' ? 'sparkles-outline' : 'create-outline'}
        label={inputMode === 'manual' ? '自動入力に切り替え' : '手動入力に切り替え'}
        disabled={isGenerating}
        onPress={inputMode === 'manual' ? onOpenAutoInput : onSwitchToManualInput}
      />
    </View>
  </View>
);

const LogScreen = ({
  records,
  weekly,
  monthly,
}: {
  records: SleepRecord[];
  weekly: Array<{ label: string; hours: number; rank: Rank }>;
  monthly: Array<{ label: string; avgHours: number; avgRank: Rank }>;
}) => (
  <ScreenShell title="記録">
    <AnimatedEntry delay={70}>
      <View style={styles.card}>
        <Text style={styles.cardTitle}>週間トレンド</Text>
        <WeeklyChart data={weekly} />
      </View>
    </AnimatedEntry>

    <AnimatedEntry delay={130}>
      <View style={styles.card}>
        <Text style={styles.cardTitle}>月間トレンド</Text>
        <MonthlyTrend data={monthly} />
      </View>
    </AnimatedEntry>

    <AnimatedEntry delay={190}>
      <View style={styles.card}>
        <Text style={styles.cardTitle}>睡眠履歴</Text>
        {records.slice(0, 8).map((record, index) => (
          <View key={record.id} style={[styles.recordRow, index === 0 && styles.recordRowFirst]}>
            <View style={styles.recordDateWrap}>
              <Text style={styles.recordDate}>{record.date}</Text>
              <Text style={styles.recordTime}>
                {record.sleepAt} - {record.wakeAt}
              </Text>
            </View>
            <View style={styles.recordInfoWrap}>
              <Text style={styles.recordHours}>{record.hours.toFixed(1)}時間</Text>
              <Text style={styles.recordMood}>{moodLabel(record.mood)}</Text>
            </View>
            <RankBadge rank={record.rank} compact />
          </View>
        ))}
      </View>
    </AnimatedEntry>
  </ScreenShell>
);

const LibraryScreen = ({ snapshots }: { snapshots: Snapshot[] }) => {
  const [selected, setSelected] = useState<Snapshot | null>(null);

  return (
    <LinearGradient colors={[palette.bgStart, palette.bgEnd]} style={styles.screen}>
      <SafeAreaView style={styles.screenSafe} edges={['top', 'left', 'right']}>
        <ScrollView contentContainerStyle={styles.scrollContent}>
          <AnimatedEntry>
            <View style={styles.headerWrap}>
              <Text style={styles.headerTitle}>ライブラリ</Text>
            </View>
          </AnimatedEntry>

          {snapshots.length === 0 ? (
            <AnimatedEntry delay={70}>
              <ImageBackground source={getGardenImage(0)} style={styles.emptyStateCard} imageStyle={styles.emptyStateImage}>
                <View style={styles.emptyStateOverlay}>
                  <Text style={styles.emptyStateTitle}>まだスナップショットはありません</Text>
                  <Text style={styles.emptyStateDescription}>7日間の庭を完走すると、ここに保存されます。</Text>
                </View>
              </ImageBackground>
            </AnimatedEntry>
          ) : (
            <AnimatedEntry delay={70}>
              <View style={styles.snapshotGrid}>
                {snapshots.map((snapshot) => (
                  <Pressable key={snapshot.id} style={styles.snapshotTile} onPress={() => setSelected(snapshot)}>
                    <ImageBackground
                      source={getGardenImage(snapshot.imageDay)}
                      style={styles.snapshotTileImage}
                      imageStyle={styles.snapshotTileImageInner}
                    >
                      <View style={styles.snapshotTileOverlay}>
                        <Text style={styles.snapshotTileDate}>{snapshot.createdAt}</Text>
                      </View>
                    </ImageBackground>
                  </Pressable>
                ))}
              </View>
            </AnimatedEntry>
          )}
        </ScrollView>
      </SafeAreaView>

      <Modal animationType="fade" transparent visible={Boolean(selected)} onRequestClose={() => setSelected(null)}>
        <View style={styles.modalBackdrop}>
          <View style={styles.modalCard}>
            <ImageBackground
              source={selected ? getGardenImage(selected.imageDay) : getGardenImage(0)}
              style={styles.modalImage}
              imageStyle={styles.modalImageInner}
            />

            <Text style={styles.modalTitle}>{selected?.theme}</Text>
            <Text style={styles.modalLine}>{selected?.createdAt}</Text>
            {selected?.note ? <Text style={styles.modalNote}>{selected.note}</Text> : null}

            <View style={styles.modalRanks}>
              {selected?.rankHistory.map((rank, index) => <RankBadge key={`${rank}-${index}`} rank={rank} compact />)}
            </View>

            <Pressable style={styles.modalClose} onPress={() => setSelected(null)}>
              <Text style={styles.modalCloseText}>閉じる</Text>
            </Pressable>
          </View>
        </View>
      </Modal>
    </LinearGradient>
  );
};

const StartupGardenIntro = ({
  visible,
  onComplete,
}: {
  visible: boolean;
  onComplete: () => void;
}) => {
  const overlayOpacity = useRef(new Animated.Value(1)).current;
  const copyOpacity = useRef(new Animated.Value(0)).current;
  const cardOpacity = useRef(new Animated.Value(0)).current;
  const cardScale = useRef(new Animated.Value(0.88)).current;
  const cardLift = useRef(new Animated.Value(18)).current;
  const cardGlow = useRef(new Animated.Value(0)).current;
  const cardImageScale = useRef(new Animated.Value(1.08)).current;
  const chipsOpacity = useRef(new Animated.Value(0)).current;
  const sweepTranslate = useRef(new Animated.Value(-320)).current;
  const orbOpacity = useRef(new Animated.Value(0)).current;
  const orbLift = useRef(new Animated.Value(28)).current;
  const ringScale = useRef(new Animated.Value(0.82)).current;

  useEffect(() => {
    if (!visible) return;

    overlayOpacity.setValue(1);
    copyOpacity.setValue(0);
    cardOpacity.setValue(0);
    cardScale.setValue(0.88);
    cardLift.setValue(18);
    cardGlow.setValue(0);
    cardImageScale.setValue(1.08);
    chipsOpacity.setValue(0);
    sweepTranslate.setValue(-320);
    orbOpacity.setValue(0);
    orbLift.setValue(28);
    ringScale.setValue(0.82);

    const animation = Animated.sequence([
      Animated.parallel([
        Animated.timing(copyOpacity, {
          toValue: 1,
          duration: 540,
          easing: Easing.out(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.timing(cardOpacity, {
          toValue: 1,
          duration: 680,
          easing: Easing.out(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.spring(cardScale, {
          toValue: 1,
          damping: 14,
          mass: 0.8,
          stiffness: 120,
          useNativeDriver: true,
        }),
        Animated.spring(cardLift, {
          toValue: 0,
          damping: 16,
          mass: 0.85,
          stiffness: 140,
          useNativeDriver: true,
        }),
        Animated.timing(cardGlow, {
          toValue: 1,
          duration: 760,
          easing: Easing.out(Easing.quad),
          useNativeDriver: true,
        }),
        Animated.timing(orbOpacity, {
          toValue: 1,
          duration: 840,
          easing: Easing.out(Easing.quad),
          useNativeDriver: true,
        }),
        Animated.spring(ringScale, {
          toValue: 1,
          damping: 15,
          mass: 0.8,
          stiffness: 120,
          useNativeDriver: true,
        }),
      ]),
      Animated.parallel([
        Animated.timing(sweepTranslate, {
          toValue: 320,
          duration: 1680,
          easing: Easing.inOut(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.timing(chipsOpacity, {
          toValue: 1,
          duration: 780,
          easing: Easing.out(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.timing(cardImageScale, {
          toValue: 1,
          duration: 1860,
          easing: Easing.out(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.timing(orbLift, {
          toValue: -24,
          duration: 1760,
          easing: Easing.inOut(Easing.quad),
          useNativeDriver: true,
        }),
      ]),
      Animated.parallel([
        Animated.timing(cardGlow, {
          toValue: 0.6,
          duration: 520,
          useNativeDriver: true,
        }),
        Animated.timing(orbOpacity, {
          toValue: 0.34,
          duration: 520,
          useNativeDriver: true,
        }),
      ]),
      Animated.delay(320),
      Animated.parallel([
        Animated.timing(overlayOpacity, {
          toValue: 0,
          duration: 520,
          easing: Easing.out(Easing.quad),
          useNativeDriver: true,
        }),
        Animated.timing(copyOpacity, {
          toValue: 0,
          duration: 420,
          useNativeDriver: true,
        }),
      ]),
    ]);

    animation.start(({ finished }) => {
      if (finished) {
        onComplete();
      }
    });

    return () => animation.stop();
  }, [
    cardGlow,
    cardImageScale,
    cardLift,
    cardOpacity,
    cardScale,
    chipsOpacity,
    copyOpacity,
    onComplete,
    orbLift,
    orbOpacity,
    overlayOpacity,
    ringScale,
    sweepTranslate,
    visible,
  ]);

  if (!visible) return null;

  return (
    <Modal transparent visible={visible} animationType="none" onRequestClose={() => undefined}>
      <Animated.View style={[styles.startupBackdrop, { opacity: overlayOpacity }]}>
        <SafeAreaView style={styles.startupSafe} edges={['top', 'left', 'right', 'bottom']}>
          <Animated.View
            pointerEvents="none"
            style={[
              styles.startupOrb,
              styles.startupOrbLeft,
              {
                opacity: orbOpacity,
                transform: [{ translateY: orbLift }],
              },
            ]}
          />
          <Animated.View
            pointerEvents="none"
            style={[
              styles.startupOrb,
              styles.startupOrbRight,
              {
                opacity: orbOpacity,
                transform: [{ translateY: Animated.multiply(orbLift, -0.82) }],
              },
            ]}
          />

          <Animated.View style={[styles.startupCopyWrap, { opacity: copyOpacity }]}>
            <Text style={styles.startupEyebrow}>Slumber Garden</Text>
            <Text style={styles.startupTitle}>庭が芽吹く瞬間を準備しています</Text>
            <Text style={styles.startupDescription}>朝の光が差し込むように、最初の庭をゆっくり立ち上げています。</Text>
          </Animated.View>

          <Animated.View
            style={[
              styles.startupCard,
              {
                opacity: cardOpacity,
                transform: [{ translateY: cardLift }, { scale: cardScale }],
              },
            ]}
          >
            <Animated.View
              pointerEvents="none"
              style={[
                styles.startupCardGlow,
                {
                  opacity: cardGlow,
                  transform: [{ scale: ringScale }],
                },
              ]}
            />
            <Animated.View style={{ transform: [{ scale: cardImageScale }] }}>
              <ImageBackground source={getGardenImage(0)} style={styles.startupCardImage} imageStyle={styles.startupCardImageInner}>
                <Animated.View style={[styles.startupSweep, { transform: [{ translateX: sweepTranslate }] }]} />
                <View style={styles.startupCardOverlay}>
                  <View style={styles.glassPill}>
                    <Text style={styles.glassPillText}>0日目の庭</Text>
                  </View>

                  <View style={styles.startupSequenceWrap}>
                    <Animated.View style={[styles.sequenceRow, { opacity: chipsOpacity }]}>
                      {cycleRanks.map((_, index) => (
                        <View key={`startup-chip-${index}`} style={[styles.sequenceChip, styles.sequenceChipIdle]} />
                      ))}
                    </Animated.View>
                    <Text style={styles.startupSequenceText}>ここから7日間の庭づくりが始まります</Text>
                  </View>
                </View>
              </ImageBackground>
            </Animated.View>
          </Animated.View>
        </SafeAreaView>
      </Animated.View>
    </Modal>
  );
};

const GardenCompletionModal = ({
  visible,
  snapshot,
  onSave,
  isSaving,
}: {
  visible: boolean;
  snapshot: Snapshot | null;
  onSave: () => void;
  isSaving: boolean;
}) => {
  const backdropOpacity = useRef(new Animated.Value(0)).current;
  const cardOpacity = useRef(new Animated.Value(0)).current;
  const cardScale = useRef(new Animated.Value(0.9)).current;
  const ringOpacity = useRef(new Animated.Value(0)).current;
  const ringScale = useRef(new Animated.Value(0.82)).current;
  const sparkOpacity = useRef(new Animated.Value(0)).current;
  const sparkLift = useRef(new Animated.Value(24)).current;

  useEffect(() => {
    if (!visible) return;

    backdropOpacity.setValue(0);
    cardOpacity.setValue(0);
    cardScale.setValue(0.9);
    ringOpacity.setValue(0);
    ringScale.setValue(0.82);
    sparkOpacity.setValue(0);
    sparkLift.setValue(24);

    Animated.parallel([
      Animated.timing(backdropOpacity, {
        toValue: 1,
        duration: 280,
        easing: Easing.out(Easing.quad),
        useNativeDriver: true,
      }),
      Animated.timing(cardOpacity, {
        toValue: 1,
        duration: 320,
        useNativeDriver: true,
      }),
      Animated.spring(cardScale, {
        toValue: 1,
        damping: 14,
        mass: 0.78,
        stiffness: 150,
        useNativeDriver: true,
      }),
      Animated.timing(ringOpacity, {
        toValue: 1,
        duration: 520,
        useNativeDriver: true,
      }),
      Animated.spring(ringScale, {
        toValue: 1,
        damping: 13,
        mass: 0.8,
        stiffness: 130,
        useNativeDriver: true,
      }),
      Animated.timing(sparkOpacity, {
        toValue: 1,
        duration: 620,
        useNativeDriver: true,
      }),
      Animated.timing(sparkLift, {
        toValue: -14,
        duration: 1700,
        easing: Easing.inOut(Easing.quad),
        useNativeDriver: true,
      }),
    ]).start();
  }, [backdropOpacity, cardOpacity, cardScale, ringOpacity, ringScale, sparkLift, sparkOpacity, visible]);

  if (!visible) return null;

  return (
    <Modal animationType="none" transparent visible={visible} onRequestClose={() => undefined}>
      <Animated.View style={[styles.gardenCelebrationBackdrop, { opacity: backdropOpacity }]}>
        <Animated.View
          pointerEvents="none"
          style={[
            styles.gardenCelebrationRing,
            {
              opacity: ringOpacity,
              transform: [{ scale: ringScale }],
            },
          ]}
        />
        <Animated.View
          pointerEvents="none"
          style={[
            styles.gardenCelebrationSpark,
            styles.gardenCelebrationSparkLeft,
            {
              opacity: sparkOpacity,
              transform: [{ translateY: sparkLift }],
            },
          ]}
        />
        <Animated.View
          pointerEvents="none"
          style={[
            styles.gardenCelebrationSpark,
            styles.gardenCelebrationSparkRight,
            {
              opacity: sparkOpacity,
              transform: [{ translateY: Animated.multiply(sparkLift, -0.7) }],
            },
          ]}
        />

        <Animated.View
          style={[
            styles.gardenCelebrationCard,
            {
              opacity: cardOpacity,
              transform: [{ scale: cardScale }],
            },
          ]}
        >
          <View style={styles.gardenCelebrationBadge}>
            <Ionicons name="sparkles" size={16} color={palette.bgStart} />
            <Text style={styles.gardenCelebrationBadgeText}>Garden Complete</Text>
          </View>

          <ImageBackground
            source={getGardenImage(snapshot?.imageDay ?? cycleRanks.length)}
            style={styles.gardenCelebrationImage}
            imageStyle={styles.gardenCelebrationImageInner}
          >
            <View style={styles.gardenCelebrationImageOverlay}>
              <Text style={styles.gardenCelebrationImageLabel}>{snapshot?.theme ?? '真夜中の庭'}</Text>
            </View>
          </ImageBackground>

          <Text style={styles.gardenCelebrationTitle}>庭が完成しました</Text>
          <Text style={styles.gardenCelebrationDescription}>
            7日間の成長がひと区切りです。保存するとライブラリに収まり、次の庭を0日目から始めます。
          </Text>

          <Pressable disabled={isSaving} style={({ pressed }) => [styles.primaryButton, isSaving && styles.actionButtonDisabled, pressed && !isSaving && styles.actionButtonPressed]} onPress={onSave}>
            <Text style={styles.primaryButtonText}>{isSaving ? '保存しています...' : 'ライブラリに保存'}</Text>
          </Pressable>
        </Animated.View>
      </Animated.View>
    </Modal>
  );
};

const LibraryAbsorbOverlay = ({
  visible,
  snapshot,
  onComplete,
}: {
  visible: boolean;
  snapshot: Snapshot | null;
  onComplete: () => void;
}) => {
  const overlayOpacity = useRef(new Animated.Value(0)).current;
  const cardScale = useRef(new Animated.Value(1)).current;
  const cardOpacity = useRef(new Animated.Value(1)).current;
  const cardTranslateY = useRef(new Animated.Value(0)).current;
  const ringScale = useRef(new Animated.Value(1)).current;
  const ringOpacity = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    if (!visible) return;

    overlayOpacity.setValue(0);
    cardScale.setValue(1);
    cardOpacity.setValue(1);
    cardTranslateY.setValue(0);
    ringScale.setValue(1);
    ringOpacity.setValue(0);

    const animation = Animated.sequence([
      Animated.parallel([
        Animated.timing(overlayOpacity, {
          toValue: 1,
          duration: 120,
          useNativeDriver: true,
        }),
        Animated.timing(ringOpacity, {
          toValue: 1,
          duration: 220,
          useNativeDriver: true,
        }),
      ]),
      Animated.parallel([
        Animated.timing(cardTranslateY, {
          toValue: screenHeight / 2 - 72,
          duration: 960,
          easing: Easing.in(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.timing(cardScale, {
          toValue: 0.12,
          duration: 960,
          easing: Easing.in(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.timing(cardOpacity, {
          toValue: 0.18,
          duration: 880,
          easing: Easing.in(Easing.quad),
          useNativeDriver: true,
        }),
        Animated.timing(ringScale, {
          toValue: 0.18,
          duration: 940,
          easing: Easing.in(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.timing(ringOpacity, {
          toValue: 0,
          duration: 940,
          easing: Easing.in(Easing.quad),
          useNativeDriver: true,
        }),
      ]),
      Animated.timing(overlayOpacity, {
        toValue: 0,
        duration: 160,
        useNativeDriver: true,
      }),
    ]);

    animation.start(({ finished }) => {
      if (finished) {
        onComplete();
      }
    });

    return () => animation.stop();
  }, [cardOpacity, cardScale, cardTranslateY, onComplete, overlayOpacity, ringOpacity, ringScale, visible]);

  if (!visible) return null;

  return (
    <Modal animationType="none" transparent visible={visible} onRequestClose={() => undefined}>
      <Animated.View style={[styles.libraryAbsorbBackdrop, { opacity: overlayOpacity }]}>
        <Animated.View
          pointerEvents="none"
          style={[
            styles.libraryAbsorbRing,
            {
              opacity: ringOpacity,
              transform: [{ translateY: cardTranslateY }, { scale: ringScale }],
            },
          ]}
        />

        <Animated.View
          style={[
            styles.libraryAbsorbCard,
            {
              opacity: cardOpacity,
              transform: [{ translateY: cardTranslateY }, { scale: cardScale }],
            },
          ]}
        >
          <ImageBackground
            source={getGardenImage(snapshot?.imageDay ?? cycleRanks.length)}
            style={styles.libraryAbsorbImage}
            imageStyle={styles.libraryAbsorbImageInner}
          />
        </Animated.View>
      </Animated.View>
    </Modal>
  );
};

export default function App() {
  const [groteskLoaded] = useGroteskFonts({
    SpaceGrotesk_600SemiBold,
    SpaceGrotesk_700Bold,
  });
  const [notoLoaded] = useNotoFonts({
    NotoSansJP_400Regular,
    NotoSansJP_500Medium,
    NotoSansJP_700Bold,
  });

  const [records, setRecords] = useState<SleepRecord[]>(initialRecords);
  const [garden, setGarden] = useState<GardenState>(initialGarden);
  const [snapshots, setSnapshots] = useState<Snapshot[]>(initialSnapshots);
  const [inputMode, setInputMode] = useState<InputMode>('manual');
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSavingSnapshot, setIsSavingSnapshot] = useState(false);
  const [status, setStatus] = useState('');
  const [sleepPhase, setSleepPhase] = useState<SleepPhase>('awake');
  const [revealToken, setRevealToken] = useState(0);
  const [sleepButtonPulse, setSleepButtonPulse] = useState(0);
  const [wakeButtonPulse, setWakeButtonPulse] = useState(0);
  const [settingsVisible, setSettingsVisible] = useState(false);
  const [autoInputVisible, setAutoInputVisible] = useState(false);
  const [completionSnapshot, setCompletionSnapshot] = useState<Snapshot | null>(null);
  const [absorbSnapshot, setAbsorbSnapshot] = useState<Snapshot | null>(null);
  const [launchPhase, setLaunchPhase] = useState<LaunchPhase>('animation');
  const lastPersistedWidgetStateRef = useRef<PersistedWidgetState | null>(null);

  const weekly = useMemo(() => buildWeeklyTrend(records), [records]);
  const monthly = useMemo(() => buildMonthlyTrend(records), [records]);

  const persistHomeWidgetState = ({
    nextGarden = garden,
    nextRecords = records,
    nextSleepPhase = sleepPhase,
    nextStatus = status,
    nextInputMode = inputMode,
  }: {
    nextGarden?: GardenState;
    nextRecords?: SleepRecord[];
    nextSleepPhase?: SleepPhase;
    nextStatus?: string;
    nextInputMode?: InputMode;
  }) => {
    if (!widgetBridgeAvailable) return;

    const nextState: PersistedWidgetState = {
      garden: nextGarden,
      records: nextRecords,
      sleepPhase: toPersistedSleepPhase(nextSleepPhase),
      status: nextStatus,
      inputMode: nextInputMode,
    };

    lastPersistedWidgetStateRef.current = nextState;
    void persistWidgetState(nextState);
  };

  useEffect(() => {
    if (!widgetBridgeAvailable) return;

    let active = true;

    const applyPersistedState = (persistedState: PersistedWidgetState) => {
      const previousState = lastPersistedWidgetStateRef.current;
      const shouldReveal =
        previousState?.sleepPhase === 'sleeping' &&
        persistedState.sleepPhase === 'awake' &&
        persistedState.garden.day !== previousState.garden.day;

      lastPersistedWidgetStateRef.current = persistedState;
      setGarden(persistedState.garden);
      setRecords(persistedState.records);
      setSleepPhase(persistedState.sleepPhase);
      setStatus(persistedState.status);
      setInputMode(persistedState.inputMode);

      if (shouldReveal) {
        setRevealToken((prev) => prev + 1);
      }
    };

    const syncPersistedState = async (initializeIfMissing: boolean) => {
      const persistedState = await loadPersistedWidgetState();
      if (!active) return;

      if (persistedState) {
        applyPersistedState(persistedState);
        return;
      }

      if (initializeIfMissing) {
        const seedState = initialPersistedWidgetState;
        lastPersistedWidgetStateRef.current = seedState;
        void persistWidgetState(seedState);
      }
    };

    void syncPersistedState(true);

    const subscription = AppState.addEventListener('change', (nextState) => {
      if (nextState === 'active') {
        void syncPersistedState(false);
      }
    });

    return () => {
      active = false;
      subscription.remove();
    };
  }, []);

  useEffect(() => {
    if (sleepPhase !== 'revealing') return;

    const timeout = setTimeout(() => {
      setSleepPhase('awake');
    }, 1400);

    return () => clearTimeout(timeout);
  }, [sleepPhase]);

  const handleSleepPress = () => {
    setSleepButtonPulse((prev) => prev + 1);

    if (isGenerating || completionSnapshot || absorbSnapshot) return;

    if (sleepPhase !== 'awake') {
      setStatus('すでに就寝を記録済みです。起床で庭を目覚めさせましょう。');
      return;
    }

    const nextGarden: GardenState = { ...garden, generationState: 'generating' };
    const nextStatus = 'おやすみなさい。庭が暗がりのなかで育ち始めました。';

    setSleepPhase('sleeping');
    setGarden(nextGarden);
    setStatus(nextStatus);
    persistHomeWidgetState({
      nextGarden,
      nextSleepPhase: 'sleeping',
      nextStatus,
    });
  };

  const handleWakePress = async () => {
    setWakeButtonPulse((prev) => prev + 1);

    if (isGenerating || completionSnapshot || absorbSnapshot) return;
    if (sleepPhase !== 'sleeping') {
      setStatus('先に「就寝」を押すと、眠っているあいだの成長演出が始まります。');
      return;
    }

    const nextRecord = generateNextSleepRecord(garden);
    const nextGarden = evolveGarden(garden);
    const snapshot = nextGarden.cycleCompleted ? createSnapshot(nextGarden) : null;

    setIsGenerating(true);
    setStatus('おはようございます。朝の光で庭をひらいています...');

    await wait(980);

    setRecords((prev) => [nextRecord, ...prev]);
    setGarden(nextGarden);
    setRevealToken((prev) => prev + 1);
    setSleepPhase('revealing');

    if (snapshot) {
      await wait(520);
      setCompletionSnapshot(snapshot);
      setStatus('庭が完成しました。ライブラリに保存して次の庭を始めましょう。');
    } else {
      setStatus(rankStatusText(nextRecord.rank));
    }

    setIsGenerating(false);

    persistHomeWidgetState({
      nextGarden,
      nextRecords: [nextRecord, ...records],
      nextSleepPhase: 'awake',
      nextStatus: snapshot ? '庭が完成しました。ライブラリに保存して次の庭を始めましょう。' : rankStatusText(nextRecord.rank),
    });
  };

  const handleAutoInputConnect = () => {
    setInputMode('auto');
    setAutoInputVisible(false);
    setSleepPhase('awake');
    setStatus('自動入力中です。次回の起床後に睡眠データを反映します。');
    persistHomeWidgetState({
      nextInputMode: 'auto',
      nextSleepPhase: 'awake',
      nextStatus: '自動入力中です。次回の起床後に睡眠データを反映します。',
    });
  };

  const handleLaunchAnimationComplete = () => {
    setLaunchPhase('done');
  };

  const handleSwitchToManualInput = () => {
    setInputMode('manual');
    setStatus('手動入力に切り替えました。');
    persistHomeWidgetState({
      nextInputMode: 'manual',
      nextStatus: '手動入力に切り替えました。',
    });
  };

  const handleSaveSnapshot = () => {
    if (!completionSnapshot || isSavingSnapshot) return;

    setIsSavingSnapshot(true);
    setCompletionSnapshot(null);
    setAbsorbSnapshot(completionSnapshot);
  };

  const handleAbsorbComplete = () => {
    if (!absorbSnapshot) return;

    setSnapshots((prev) => [absorbSnapshot, ...prev]);
    setAbsorbSnapshot(null);
    setIsSavingSnapshot(false);
    setGarden(initialGarden);
    setSleepPhase('awake');
    setStatus('ライブラリに保存しました。新しい庭を0日目から始めます。');
    persistHomeWidgetState({
      nextGarden: initialGarden,
      nextSleepPhase: 'awake',
      nextStatus: 'ライブラリに保存しました。新しい庭を0日目から始めます。',
    });
  };

  if (!groteskLoaded || !notoLoaded) {
    return (
      <SafeAreaProvider>
        <LinearGradient colors={[palette.bgStart, palette.bgEnd]} style={styles.loadingWrap}>
          <ActivityIndicator size="large" color={palette.primary} />
        </LinearGradient>
      </SafeAreaProvider>
    );
  }

  return (
    <SafeAreaProvider>
      <NavigationContainer theme={appTheme}>
        <StatusBar style="light" />
        <Tab.Navigator
          screenOptions={({ route }) => ({
            headerShown: false,
            tabBarStyle: styles.tabBar,
            tabBarActiveTintColor: palette.text,
            tabBarInactiveTintColor: palette.tabInactive,
            tabBarLabelStyle: styles.tabBarLabel,
            tabBarIcon: ({ color, size }) => {
              const iconName: keyof typeof Ionicons.glyphMap =
                route.name === 'Home'
                  ? 'leaf-outline'
                  : route.name === 'Log'
                    ? 'bar-chart-outline'
                    : 'albums-outline';

              return <Ionicons name={iconName} size={size} color={color} />;
            },
          })}
        >
          <Tab.Screen name="Home" options={{ tabBarLabel: 'ホーム' }}>
            {() => (
              <HomeScreen
                garden={garden}
                sleepPhase={sleepPhase}
                revealToken={revealToken}
                inputMode={inputMode}
                isGenerating={isGenerating}
                status={status}
                sleepButtonPulse={sleepButtonPulse}
                wakeButtonPulse={wakeButtonPulse}
                onSleepPress={handleSleepPress}
                onWakePress={handleWakePress}
                onOpenSettings={() => setSettingsVisible(true)}
                onOpenAutoInput={() => setAutoInputVisible(true)}
                onSwitchToManualInput={handleSwitchToManualInput}
              />
            )}
          </Tab.Screen>
          <Tab.Screen name="Library" options={{ tabBarLabel: 'ライブラリ' }}>
            {() => <LibraryScreen snapshots={snapshots} />}
          </Tab.Screen>
          <Tab.Screen name="Log" options={{ tabBarLabel: '記録' }}>
            {() => <LogScreen records={records} weekly={weekly} monthly={monthly} />}
          </Tab.Screen>
        </Tab.Navigator>

        <Modal animationType="slide" visible={settingsVisible} onRequestClose={() => setSettingsVisible(false)}>
          <SettingsScreen
            onClose={() => setSettingsVisible(false)}
            onOpenAutoInput={() => setAutoInputVisible(true)}
          />
        </Modal>

        <Modal animationType="slide" visible={autoInputVisible} onRequestClose={() => setAutoInputVisible(false)}>
          <AutoInputScreen onClose={() => setAutoInputVisible(false)} onConnect={handleAutoInputConnect} />
        </Modal>

        <StartupGardenIntro visible={launchPhase === 'animation'} onComplete={handleLaunchAnimationComplete} />
        <GardenCompletionModal visible={Boolean(completionSnapshot)} snapshot={completionSnapshot} onSave={handleSaveSnapshot} isSaving={isSavingSnapshot} />
        <LibraryAbsorbOverlay visible={Boolean(absorbSnapshot)} snapshot={absorbSnapshot} onComplete={handleAbsorbComplete} />
      </NavigationContainer>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  loadingWrap: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  screen: {
    flex: 1,
  },
  screenSafe: {
    flex: 1,
  },
  scrollContent: {
    paddingHorizontal: 16,
    paddingTop: 10,
    paddingBottom: 120,
    gap: 14,
  },
  headerWrap: {
    paddingHorizontal: 2,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 12,
  },
  headerTitle: {
    flex: 1,
    color: palette.text,
    fontSize: 30,
    letterSpacing: -0.8,
    fontFamily: fonts.headingBold,
  },
  headerActionSlot: {
    alignItems: 'flex-end',
  },
  headerIconButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'rgba(255,255,255,0.06)',
    borderWidth: 1,
    borderColor: palette.border,
  },
  card: {
    backgroundColor: palette.card,
    borderRadius: 24,
    borderWidth: 1,
    borderColor: palette.border,
    padding: 16,
    gap: 14,
  },
  cardTitle: {
    color: palette.text,
    fontSize: 16,
    fontFamily: fonts.bodyBold,
  },
  sectionEyebrow: {
    color: palette.textMuted,
    fontSize: 11,
    letterSpacing: 1.2,
    fontFamily: fonts.heading,
  },
  sectionHeroTitle: {
    color: palette.text,
    fontSize: 24,
    lineHeight: 32,
    fontFamily: fonts.headingBold,
  },
  sectionHeroDescription: {
    color: palette.textMuted,
    fontSize: 13,
    lineHeight: 21,
    fontFamily: fonts.body,
  },
  gardenCard: {
    borderRadius: 28,
    overflow: 'hidden',
    borderWidth: 1,
    borderColor: palette.borderStrong,
    backgroundColor: palette.card,
  },
  gardenCardCompact: {
    borderRadius: 24,
  },
  gardenImage: {
    minHeight: 430,
    position: 'relative',
    justifyContent: 'space-between',
  },
  gardenImageCompact: {
    minHeight: 220,
  },
  gardenImageInner: {
    resizeMode: 'cover',
  },
  gardenRevealGlow: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: 'rgba(255,255,255,0.12)',
  },
  gardenRevealBadge: {
    position: 'absolute',
    top: 18,
    right: 18,
    zIndex: 3,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 999,
    backgroundColor: 'rgba(245,247,244,0.92)',
  },
  gardenRevealBadgeText: {
    color: palette.bgStart,
    fontSize: 12,
    fontFamily: fonts.bodyBold,
  },
  gardenTopRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    padding: 16,
    zIndex: 4,
  },
  gardenTopRowCompact: {
    paddingHorizontal: 14,
    paddingTop: 14,
    paddingBottom: 10,
  },
  gardenTopActionSlot: {
    alignItems: 'flex-end',
  },
  glassPill: {
    paddingHorizontal: 12,
    paddingVertical: 7,
    borderRadius: 999,
    backgroundColor: 'rgba(0,0,0,0.48)',
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.16)',
  },
  glassPillCompact: {
    paddingHorizontal: 11,
    paddingVertical: 6,
  },
  glassPillText: {
    color: palette.text,
    fontSize: 12,
    fontFamily: fonts.heading,
  },
  glassPillTextCompact: {
    fontSize: 11,
  },
  gardenOverlay: {
    backgroundColor: palette.overlay,
    padding: 16,
    zIndex: 2,
  },
  gardenOverlayCompact: {
    paddingHorizontal: 14,
    paddingVertical: 12,
  },
  gardenSleepOverlay: {
    ...StyleSheet.absoluteFillObject,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'rgba(0,0,0,0.82)',
    zIndex: 3,
  },
  growthCore: {
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  growthCoreCompact: {
    gap: 6,
    paddingHorizontal: 24,
  },
  growthHalo: {
    position: 'absolute',
    width: 150,
    height: 150,
    borderRadius: 75,
    backgroundColor: 'rgba(255,255,255,0.18)',
  },
  growthHaloCompact: {
    width: 112,
    height: 112,
    borderRadius: 56,
  },
  growthLabel: {
    color: palette.text,
    fontSize: 26,
    fontFamily: fonts.headingBold,
  },
  growthLabelCompact: {
    fontSize: 20,
  },
  growthDescription: {
    color: 'rgba(245,247,244,0.78)',
    fontSize: 13,
    lineHeight: 20,
    textAlign: 'center',
    fontFamily: fonts.body,
  },
  growthDescriptionCompact: {
    fontSize: 11,
    lineHeight: 17,
  },
  growthDotsRow: {
    flexDirection: 'row',
    gap: 10,
    marginTop: 4,
  },
  growthDotsRowCompact: {
    gap: 8,
    marginTop: 2,
  },
  growthDot: {
    width: 9,
    height: 9,
    borderRadius: 999,
    backgroundColor: palette.text,
  },
  growthDotCompact: {
    width: 7,
    height: 7,
  },
  sequenceRow: {
    flexDirection: 'row',
    gap: 6,
  },
  sequenceRowCompact: {
    gap: 5,
  },
  sequenceChip: {
    flex: 1,
    borderRadius: 999,
    minHeight: 8,
  },
  sequenceChipCompact: {
    minHeight: 6,
  },
  sequenceChipActive: {
    backgroundColor: palette.progressFill,
  },
  sequenceChipIdle: {
    backgroundColor: palette.progressTrack,
  },
  manualSection: {
    paddingHorizontal: 2,
    gap: 12,
  },
  homeScreenRoot: {
    flex: 1,
  },
  homeFloatingSwitchWrap: {
    position: 'absolute',
    right: 18,
    bottom: 102,
  },
  widgetActionButton: {
    minHeight: 36,
    paddingHorizontal: 12,
    borderRadius: 999,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 6,
  },
  widgetActionButtonPrimary: {
    backgroundColor: palette.text,
  },
  widgetActionButtonSecondary: {
    backgroundColor: 'rgba(15,17,16,0.86)',
    borderWidth: 1,
    borderColor: palette.borderStrong,
  },
  widgetActionPrimaryText: {
    color: palette.bgStart,
    fontSize: 12,
    fontFamily: fonts.bodyBold,
  },
  widgetActionSecondaryText: {
    color: palette.text,
    fontSize: 12,
    fontFamily: fonts.bodyBold,
  },
  actionRow: {
    flexDirection: 'row',
    gap: 10,
  },
  modeSwitchButton: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: 12,
    paddingVertical: 9,
    borderRadius: 999,
    backgroundColor: 'rgba(255,255,255,0.04)',
    borderWidth: 1,
    borderColor: palette.border,
  },
  modeSwitchButtonPressed: {
    opacity: 0.88,
  },
  modeSwitchButtonDisabled: {
    opacity: 0.5,
  },
  modeSwitchButtonText: {
    color: palette.textMuted,
    fontSize: 12,
    fontFamily: fonts.bodyMedium,
  },
  autoModeCard: {
    padding: 18,
    gap: 10,
    borderRadius: 24,
    backgroundColor: 'rgba(255,255,255,0.04)',
    borderWidth: 1,
    borderColor: palette.borderStrong,
  },
  autoModeBadge: {
    alignSelf: 'flex-start',
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 999,
    backgroundColor: 'rgba(255,255,255,0.08)',
  },
  autoModeIndicator: {
    width: 8,
    height: 8,
    borderRadius: 999,
    backgroundColor: '#9be7ae',
  },
  autoModeBadgeText: {
    color: palette.text,
    fontSize: 12,
    fontFamily: fonts.bodyBold,
  },
  autoModeTitle: {
    color: palette.text,
    fontSize: 20,
    lineHeight: 28,
    fontFamily: fonts.headingBold,
  },
  autoModeDescription: {
    color: palette.textMuted,
    fontSize: 13,
    lineHeight: 20,
    fontFamily: fonts.body,
  },
  actionButtonWrap: {
    flex: 1,
    position: 'relative',
  },
  actionButtonGlow: {
    position: 'absolute',
    top: -4,
    right: -4,
    bottom: -4,
    left: -4,
    borderRadius: 20,
  },
  actionButtonGlowPrimary: {
    backgroundColor: 'rgba(245,247,244,0.24)',
  },
  actionButtonGlowSecondary: {
    backgroundColor: 'rgba(255,255,255,0.14)',
  },
  actionButtonInnerWrap: {
    flex: 1,
  },
  actionButtonScaleWrap: {
    flex: 1,
  },
  actionButton: {
    flex: 1,
    minHeight: 50,
    borderRadius: 16,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  actionButtonPressed: {
    opacity: 0.94,
  },
  actionButtonDisabled: {
    opacity: 0.6,
  },
  actionPrimary: {
    backgroundColor: palette.text,
  },
  actionSecondary: {
    backgroundColor: palette.cardStrong,
    borderWidth: 1,
    borderColor: palette.borderStrong,
  },
  actionPrimaryText: {
    color: palette.bgStart,
    fontSize: 14,
    fontFamily: fonts.bodyBold,
  },
  actionSecondaryText: {
    color: palette.text,
    fontSize: 14,
    fontFamily: fonts.bodyBold,
  },
  statusText: {
    color: palette.text,
    fontSize: 13,
    lineHeight: 20,
    fontFamily: fonts.bodyMedium,
  },
  primaryButton: {
    minHeight: 48,
    borderRadius: 16,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: palette.text,
  },
  primaryButtonCompact: {
    minHeight: 44,
    paddingHorizontal: 18,
    borderRadius: 16,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: palette.text,
  },
  primaryButtonText: {
    color: palette.bgStart,
    fontSize: 14,
    fontFamily: fonts.bodyBold,
  },
  secondaryButton: {
    minHeight: 44,
    paddingHorizontal: 16,
    borderRadius: 16,
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 1,
    borderColor: palette.borderStrong,
    backgroundColor: 'rgba(255,255,255,0.04)',
  },
  secondaryButtonText: {
    color: palette.text,
    fontSize: 13,
    fontFamily: fonts.bodyBold,
  },
  inlineNote: {
    flexDirection: 'row',
    gap: 10,
    paddingHorizontal: 14,
    paddingVertical: 12,
    borderRadius: 18,
    backgroundColor: 'rgba(255,255,255,0.04)',
    borderWidth: 1,
    borderColor: palette.border,
  },
  inlineNoteText: {
    flex: 1,
    color: palette.textMuted,
    fontSize: 12,
    lineHeight: 18,
    fontFamily: fonts.body,
  },
  settingsSection: {
    gap: 8,
  },
  settingsSectionLabel: {
    color: palette.textMuted,
    fontSize: 12,
    letterSpacing: 1.1,
    fontFamily: fonts.heading,
  },
  settingsRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    paddingVertical: 14,
  },
  settingsRowPressed: {
    backgroundColor: 'rgba(255,255,255,0.03)',
  },
  settingsRowBorder: {
    borderBottomWidth: 1,
    borderBottomColor: palette.border,
  },
  settingsIconWrap: {
    width: 38,
    height: 38,
    borderRadius: 19,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: palette.surface,
    borderWidth: 1,
    borderColor: palette.border,
  },
  settingsBody: {
    flex: 1,
    gap: 4,
  },
  settingsTitle: {
    color: palette.text,
    fontSize: 14,
    fontFamily: fonts.bodyBold,
  },
  settingsDescription: {
    color: palette.textMuted,
    fontSize: 12,
    lineHeight: 18,
    fontFamily: fonts.body,
  },
  settingsValue: {
    color: palette.text,
    fontSize: 13,
    fontFamily: fonts.heading,
  },
  guideRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    paddingVertical: 14,
  },
  guideRowBorder: {
    borderBottomWidth: 1,
    borderBottomColor: palette.border,
  },
  guideIconWrap: {
    width: 38,
    height: 38,
    borderRadius: 19,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: palette.surface,
    borderWidth: 1,
    borderColor: palette.border,
  },
  guideBody: {
    flex: 1,
    gap: 4,
  },
  guideTitle: {
    color: palette.text,
    fontSize: 14,
    fontFamily: fonts.bodyBold,
  },
  guideDescription: {
    color: palette.textMuted,
    fontSize: 12,
    lineHeight: 18,
    fontFamily: fonts.body,
  },
  chartWrap: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    gap: 8,
  },
  chartColumn: {
    flex: 1,
    alignItems: 'center',
    gap: 6,
  },
  chartBarTrack: {
    width: '100%',
    height: 118,
    justifyContent: 'flex-end',
    backgroundColor: palette.surface,
    borderRadius: 999,
    overflow: 'hidden',
  },
  chartBar: {
    width: '100%',
    borderRadius: 999,
  },
  chartValue: {
    color: palette.text,
    fontSize: 10,
    fontFamily: fonts.heading,
  },
  chartLabel: {
    color: palette.textMuted,
    fontSize: 10,
    fontFamily: fonts.body,
  },
  monthlyWrap: {
    gap: 10,
  },
  monthlyRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  monthlyLabel: {
    width: 30,
    color: palette.textMuted,
    fontSize: 12,
    fontFamily: fonts.body,
  },
  monthlyTrack: {
    flex: 1,
    height: 10,
    borderRadius: 999,
    backgroundColor: palette.surface,
    overflow: 'hidden',
  },
  monthlyFill: {
    height: '100%',
    borderRadius: 999,
  },
  monthlyValue: {
    width: 58,
    textAlign: 'right',
    color: palette.text,
    fontSize: 12,
    fontFamily: fonts.heading,
  },
  recordRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    borderTopWidth: 1,
    borderTopColor: palette.border,
    paddingTop: 12,
  },
  recordRowFirst: {
    borderTopWidth: 0,
    paddingTop: 0,
  },
  recordDateWrap: {
    flex: 1,
    gap: 3,
  },
  recordDate: {
    color: palette.text,
    fontSize: 13,
    fontFamily: fonts.bodyMedium,
  },
  recordTime: {
    color: palette.textMuted,
    fontSize: 11,
    fontFamily: fonts.body,
  },
  recordInfoWrap: {
    alignItems: 'flex-end',
    minWidth: 92,
  },
  recordHours: {
    color: palette.text,
    fontSize: 13,
    fontFamily: fonts.heading,
  },
  recordMood: {
    color: palette.textMuted,
    fontSize: 11,
    fontFamily: fonts.body,
  },
  rankBadge: {
    width: 34,
    height: 34,
    borderRadius: 17,
    alignItems: 'center',
    justifyContent: 'center',
  },
  rankBadgeCompact: {
    width: 30,
    height: 30,
    borderRadius: 15,
  },
  rankBadgeText: {
    color: '#050505',
    fontSize: 12,
    fontFamily: fonts.headingBold,
  },
  rankBadgeTextCompact: {
    fontSize: 11,
  },
  emptyStateCard: {
    minHeight: 360,
    borderRadius: 24,
    overflow: 'hidden',
    borderWidth: 1,
    borderColor: palette.borderStrong,
    justifyContent: 'flex-end',
  },
  emptyStateImage: {
    resizeMode: 'cover',
  },
  emptyStateOverlay: {
    backgroundColor: palette.overlay,
    padding: 18,
    gap: 6,
  },
  emptyStateTitle: {
    color: palette.text,
    fontSize: 18,
    fontFamily: fonts.headingBold,
  },
  emptyStateDescription: {
    color: palette.textMuted,
    fontSize: 12,
    lineHeight: 18,
    fontFamily: fonts.body,
  },
  snapshotGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
    gap: 12,
  },
  snapshotTile: {
    width: '48%',
  },
  snapshotTileImage: {
    minHeight: 220,
    justifyContent: 'flex-end',
  },
  snapshotTileImageInner: {
    borderRadius: 22,
  },
  snapshotTileOverlay: {
    backgroundColor: palette.overlay,
    padding: 12,
    borderBottomLeftRadius: 22,
    borderBottomRightRadius: 22,
    gap: 3,
  },
  snapshotTileDate: {
    color: palette.textMuted,
    fontSize: 11,
    fontFamily: fonts.body,
  },
  modalBackdrop: {
    flex: 1,
    justifyContent: 'center',
    paddingHorizontal: 22,
    backgroundColor: 'rgba(0,0,0,0.76)',
  },
  modalCard: {
    backgroundColor: palette.card,
    borderRadius: 24,
    borderWidth: 1,
    borderColor: palette.borderStrong,
    padding: 16,
    gap: 12,
  },
  modalImage: {
    minHeight: 260,
    justifyContent: 'flex-start',
  },
  modalImageInner: {
    borderRadius: 18,
    resizeMode: 'cover',
  },
  modalTitle: {
    color: palette.text,
    fontSize: 20,
    fontFamily: fonts.headingBold,
  },
  modalLine: {
    color: palette.textMuted,
    fontSize: 13,
    fontFamily: fonts.body,
  },
  modalNote: {
    color: palette.textMuted,
    fontSize: 12,
    lineHeight: 18,
    fontFamily: fonts.body,
  },
  modalRanks: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  modalClose: {
    marginTop: 4,
    minHeight: 46,
    borderRadius: 14,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: palette.text,
  },
  modalCloseText: {
    color: palette.bgStart,
    fontSize: 14,
    fontFamily: fonts.bodyBold,
  },
  startupBackdrop: {
    flex: 1,
    backgroundColor: '#040606',
  },
  startupSafe: {
    flex: 1,
    justifyContent: 'center',
    paddingHorizontal: 24,
    gap: 26,
  },
  startupOrb: {
    position: 'absolute',
    width: 180,
    height: 180,
    borderRadius: 999,
    backgroundColor: 'rgba(214,238,219,0.14)',
  },
  startupOrbLeft: {
    top: 96,
    left: -36,
  },
  startupOrbRight: {
    right: -28,
    bottom: 132,
  },
  startupCopyWrap: {
    alignItems: 'center',
    gap: 10,
  },
  startupEyebrow: {
    color: palette.textMuted,
    fontSize: 11,
    letterSpacing: 1.6,
    fontFamily: fonts.heading,
  },
  startupTitle: {
    color: palette.text,
    fontSize: 32,
    lineHeight: 39,
    textAlign: 'center',
    fontFamily: fonts.headingBold,
  },
  startupDescription: {
    color: palette.textMuted,
    fontSize: 14,
    lineHeight: 22,
    textAlign: 'center',
    fontFamily: fonts.body,
  },
  startupCard: {
    borderRadius: 28,
    overflow: 'hidden',
    borderWidth: 1,
    borderColor: palette.borderStrong,
    backgroundColor: palette.card,
    shadowColor: '#d7ead1',
    shadowOpacity: 0.12,
    shadowRadius: 30,
    shadowOffset: {
      width: 0,
      height: 18,
    },
  },
  startupCardGlow: {
    ...StyleSheet.absoluteFillObject,
    borderRadius: 28,
    backgroundColor: 'rgba(214,238,219,0.18)',
    zIndex: 1,
  },
  startupCardImage: {
    minHeight: 392,
    justifyContent: 'flex-end',
  },
  startupCardImageInner: {
    resizeMode: 'cover',
  },
  startupCardOverlay: {
    flex: 1,
    justifyContent: 'space-between',
    padding: 18,
    backgroundColor: 'rgba(0,0,0,0.16)',
  },
  startupSweep: {
    position: 'absolute',
    top: -30,
    bottom: -30,
    width: 160,
    backgroundColor: 'rgba(255,255,255,0.18)',
  },
  startupSequenceWrap: {
    gap: 10,
  },
  startupSequenceText: {
    color: 'rgba(245,247,244,0.82)',
    fontSize: 12,
    fontFamily: fonts.bodyMedium,
  },
  gardenCelebrationBackdrop: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 24,
    backgroundColor: 'rgba(0,0,0,0.78)',
  },
  gardenCelebrationRing: {
    position: 'absolute',
    width: 420,
    height: 420,
    borderRadius: 999,
    borderWidth: 1,
    borderColor: 'rgba(214,238,219,0.24)',
    backgroundColor: 'rgba(214,238,219,0.06)',
  },
  gardenCelebrationSpark: {
    position: 'absolute',
    width: 118,
    height: 118,
    borderRadius: 999,
    backgroundColor: 'rgba(255,255,255,0.12)',
  },
  gardenCelebrationSparkLeft: {
    top: 120,
    left: 26,
  },
  gardenCelebrationSparkRight: {
    right: 18,
    bottom: 160,
  },
  gardenCelebrationCard: {
    width: '100%',
    maxWidth: 372,
    backgroundColor: palette.card,
    borderRadius: 28,
    borderWidth: 1,
    borderColor: palette.borderStrong,
    padding: 18,
    gap: 14,
  },
  gardenCelebrationBadge: {
    alignSelf: 'center',
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    paddingHorizontal: 14,
    paddingVertical: 8,
    borderRadius: 999,
    backgroundColor: palette.text,
  },
  gardenCelebrationBadgeText: {
    color: palette.bgStart,
    fontSize: 12,
    fontFamily: fonts.heading,
  },
  gardenCelebrationImage: {
    minHeight: 228,
    justifyContent: 'flex-end',
  },
  gardenCelebrationImageInner: {
    borderRadius: 22,
    resizeMode: 'cover',
  },
  gardenCelebrationImageOverlay: {
    padding: 14,
    backgroundColor: 'rgba(0,0,0,0.2)',
  },
  gardenCelebrationImageLabel: {
    color: palette.text,
    fontSize: 13,
    fontFamily: fonts.bodyBold,
  },
  gardenCelebrationTitle: {
    color: palette.text,
    fontSize: 28,
    lineHeight: 34,
    textAlign: 'center',
    fontFamily: fonts.headingBold,
  },
  gardenCelebrationDescription: {
    color: palette.textMuted,
    fontSize: 13,
    lineHeight: 21,
    textAlign: 'center',
    fontFamily: fonts.body,
  },
  libraryAbsorbBackdrop: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'rgba(0,0,0,0.12)',
  },
  libraryAbsorbRing: {
    width: 168,
    height: 168,
    borderRadius: 999,
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.18)',
    backgroundColor: 'rgba(255,255,255,0.04)',
  },
  libraryAbsorbCard: {
    width: 220,
    height: 320,
    borderRadius: 26,
    overflow: 'hidden',
    borderWidth: 1,
    borderColor: palette.borderStrong,
    backgroundColor: palette.card,
    shadowColor: '#000',
    shadowOpacity: 0.24,
    shadowRadius: 18,
    shadowOffset: {
      width: 0,
      height: 12,
    },
  },
  libraryAbsorbImage: {
    flex: 1,
  },
  libraryAbsorbImageInner: {
    resizeMode: 'cover',
  },
  tabBar: {
    position: 'absolute',
    height: 76,
    borderTopWidth: 1,
    borderTopColor: palette.border,
    backgroundColor: 'rgba(9,10,10,0.98)',
    paddingBottom: 8,
    paddingTop: 8,
  },
  tabBarLabel: {
    fontSize: 11,
    fontFamily: fonts.bodyMedium,
    marginBottom: 2,
  },
});
