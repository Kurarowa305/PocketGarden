export const palette = {
  bgStart: '#020303',
  bgEnd: '#0a0c0b',
  card: '#0f1110',
  cardStrong: '#161917',
  surface: '#1c201d',
  primary: '#f5f7f4',
  text: '#f5f7f4',
  textMuted: '#9ea39d',
  border: 'rgba(255,255,255,0.08)',
  borderStrong: 'rgba(255,255,255,0.18)',
  tabInactive: '#5f655f',
  progressTrack: 'rgba(255,255,255,0.14)',
  progressFill: '#f5f7f4',
  overlay: 'rgba(0,0,0,0.68)',
  rankS: '#f5f7f4',
  rankA: '#d7ead1',
  rankB: '#d7c08b',
  rankC: '#cf8f7e',
} as const;

export const fonts = {
  heading: 'SpaceGrotesk_600SemiBold',
  headingBold: 'SpaceGrotesk_700Bold',
  body: 'NotoSansJP_400Regular',
  bodyMedium: 'NotoSansJP_500Medium',
  bodyBold: 'NotoSansJP_700Bold',
} as const;

export const rankColorMap = {
  S: palette.rankS,
  A: palette.rankA,
  B: palette.rankB,
  C: palette.rankC,
} as const;
