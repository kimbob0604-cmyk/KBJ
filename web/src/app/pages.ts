// 페이지 등록부 — 13개 페이지의 번호·제목·단계·등급(docs/PLAN.md §4·§8, DATA_TIERS §2, p3_design §6.5, p4_design §1.2).
//
// P3 에 위젯을 채우는 페이지는 1·2·4·10, P4 는 5(공시·일정의 DART 패널)·8(종목 상세), P5 는 6(매크로) — p5_design §6,
// P6 은 7(수출입 — p6_design §6, 진입 p7_trade.ts 탭 틀은 FND).
// 9(테마·밸류체인)는 사용자 결정(2026-10-15, ADR 0039)으로 stock-dashboard 테마 마스터를 받아 채웠다(단계 표기는 원래 계획
// 그대로 P5 — mixed: 대테마 분류 공개, 강도·편입 로그인). 위젯 모듈은 src/pages/p<번호>_<이름>.ts
// (진입 파일 하나 — 하위 폴더 src/pages/p8/** 는 진입 파일이 import 한다) — 아래 FOUND 에 한 줄씩 등록한다. 등록이
// 없는 번호는 빈 자리로 그린다. P5 의 6 진입 파일은 MAC 이 채웠다.
import type { PageModule } from './types';

export type PageTier = 'public' | 'login' | 'mixed';

export interface PageDef {
  n: number;
  title: string;
  /** 이 페이지를 채우는 단계 */
  phase: 'P3' | 'P4' | 'P5' | 'P6' | 'P7' | 'P8' | 'P9';
  /**
   * 공개판에서 보이는 정도(DATA_TIERS §2): public = 빈 자리도 공개 표시, login = 자물쇠,
   * mixed = 공개 위젯과 로그인 위젯이 섞임(페이지 모듈이 패널마다 정한다)
   */
  tier: PageTier;
  /** 그 단계에서 들어올 것(빈 자리 안내 문구) */
  plan: string;
  /** 공개판 자물쇠 사유(ui/lock.ts LOCK_REASONS 키 또는 문구) — tier 가 login 일 때 */
  lock?: string;
}

export const PAGES: readonly PageDef[] = [
  { n: 1, title: '시장', phase: 'P3', tier: 'mixed', plan: '지수·시장 거래대금·업종 히트맵·시장폭·투자자 수급' },
  { n: 2, title: '신고가 보드', phase: 'P3', tier: 'login', lock: 'board', plan: '역사적·52주·120일 신고가, 섹터·테마 집계, 랭킹, 탐지' },
  {
    n: 3,
    title: '진단',
    phase: 'P7',
    tier: 'mixed',
    plan: '종합 판정·공포탐욕·시장 진단·GEX 레벨(Flip·월·기대변동폭) — 공공지표 진단·이벤트는 공개',
  },
  { n: 4, title: '수급·스크리닝', phase: 'P3', tier: 'login', lock: 'investor', plan: '스크리너 6기준·투자자별·기관 7구분·종목 상세·장중 잠정' },
  // 5: DART 패널은 공개(관심종목만 보기 토글은 로그인), 경제 캘린더·뉴스는 P5 — 패널마다 등급이 달라 mixed(D-P4-15)
  { n: 5, title: '공시·일정', phase: 'P4', tier: 'mixed', plan: 'DART 공시 피드·잠정실적·오버행·내부자·실적 일정 (경제 캘린더·뉴스는 P5)' },
  // 6: 공개 = ECOS·KOSIS·FRED 정부 시리즈·경제 캘린더, 로그인 = '시장' 탭(저작권·작성기관 제한 시리즈) — D-P5-5·6
  {
    n: 6,
    title: '매크로',
    phase: 'P5',
    tier: 'mixed',
    plan: '보고서 지표·ECOS·KOSIS·FRED(정부 시리즈)·경제 캘린더(공개) / 시장 탭 — 저작권·작성기관 제한 시리즈(로그인)',
  },
  // 7: 관세청 공개 자료 전부(DATA_TIERS §1) — 탭 6(속보·품목·국가·지역·급등·104품목) + 매핑 종목 랭킹(docs/p6_design.md §6)
  {
    n: 7,
    title: '수출입',
    phase: 'P6',
    tier: 'public',
    plan: '관세청 10일 속보(1~10·1~20·월)·품목·국가·지역 탐색·급등·104품목·매핑 종목 랭킹',
  },
  // 8: 공개 = DART 재무·리포트·공시·오버행·내부자(주식 수)·TradingView, 로그인 = 시세·수급·컨센서스·밸류에이션·
  //    시나리오 적정가(구 TAM — 화면에 'TAM' 을 쓰지 않는다, D-P4-12)·금액(D-P4-15)
  {
    n: 8,
    title: '종목 상세',
    phase: 'P4',
    tier: 'mixed',
    plan: '재무·dart-report·공시·오버행·내부자(공개) / 시세·수급·컨센서스·밸류에이션 밴드·시나리오 적정가(로그인)',
  },
  // 9: 2026-10-13 Q1 로 P5 에서 뺐다가 2026-10-15 사용자 결정(ADR 0039)으로 채웠다 — stock-dashboard 테마 마스터를 받아 쓴다.
  //    공개 = 대테마 분류(섹션·밸류체인 — 사용자 작성), 로그인 = 테마 강도(시세)·편입 종목·사유(네이버 유래)
  {
    n: 9,
    title: '테마·밸류체인',
    phase: 'P5',
    tier: 'mixed',
    plan: '대테마 분류·밸류체인(공개) / 테마 강도 순위·히트맵·밸류체인 강도·편입 종목(로그인)',
  },
  {
    n: 10,
    title: 'ETF 수급',
    phase: 'P3',
    tier: 'login',
    lock: 'etf',
    plan: '순유입·투자자별·유형별·괴리율·구성종목 변동 (ETF 맵·보유 탐색·액티브 동시 편입은 P5)',
  },
  {
    n: 11,
    title: '알림·규칙',
    phase: 'P8',
    tier: 'login',
    lock: 'personal',
    plan: '규칙(DSL)·편집기·발송 이력(장중 사건 시점·마감 16:00 한 통)·알림 후 성과(1·3·5·10·20일)',
  },
  {
    n: 12,
    title: '백테스트·저널',
    phase: 'P8',
    tier: 'login',
    lock: 'personal',
    plan: '규칙 백테스트·백테스트 대 실제·분석 일지·포트폴리오(평균 단가)·상관관계·추천 성과(이관분)',
  },
  // 13 운영: P9 최소판(docs/p9_design.md §6.2, §11 Q5 — 보기 전용 표 셋: 서비스 상태·오늘 작업·발송 기록). 로그인 전용
  {
    n: 13,
    title: '운영',
    phase: 'P9',
    tier: 'login',
    lock: 'personal',
    plan: '서비스 하트비트·점검 항목·오늘 작업(마지막 시도)·발송 기록 — 보기 전용(1주 무중단 확인)',
  },
];

/** P3 에 위젯이 들어온 페이지 */
export const P3_PAGES: readonly number[] = PAGES.filter((p) => p.phase === 'P3').map((p) => p.n);

/** P4 에 위젯이 들어오는 페이지(5·8) */
export const P4_PAGES: readonly number[] = PAGES.filter((p) => p.phase === 'P4').map((p) => p.n);

/** P5 에 위젯이 들어오는 페이지(6·9 — 9 는 ADR 0039 테마 마스터로 채웠다) */
export const P5_PAGES: readonly number[] = PAGES.filter((p) => p.phase === 'P5').map((p) => p.n);

/** P6 에 위젯이 들어오는 페이지(7 — 페이지 8 겹쳐 보기 패널은 P4 페이지 안 고리, WRAP) */
export const P6_PAGES: readonly number[] = PAGES.filter((p) => p.phase === 'P6').map((p) => p.n);

/** P7 위젯 페이지 — 3 진단(docs/p7_design.md §6, mixed: 공공지표 진단·이벤트만 공개) */
export const P7_PAGES: readonly number[] = PAGES.filter((p) => p.phase === 'P7').map((p) => p.n);

/** P8 위젯 페이지 — 11 알림·규칙·12 백테스트·저널(docs/p8_design.md §6, 개인 기능 — 로그인 전부, 공개판은 자물쇠). */
export const P8_PAGES: readonly number[] = PAGES.filter((p) => p.phase === 'P8').map((p) => p.n);

/** P9 위젯 페이지 — 13 운영 최소판(docs/p9_design.md §6.2 — 로그인 전용, 공개판은 자물쇠·요청 0) */
export const P9_PAGES: readonly number[] = PAGES.filter((p) => p.phase === 'P9').map((p) => p.n);

export type PageLoader = () => Promise<PageModule>;

/**
 * 위젯 모듈 찾기 — `src/pages/p1_market.ts` 같은 진입 파일. 페이지마다 따로 불러온다(처음 보일 때). 번호는 위젯이 있는
 * 단계의 페이지만(P3 1·2·4·10 + P4 5·8 + P5 6·9 + P6 7 + P7 3 + P8 11·12 + P9 13) — 하위 폴더(`src/pages/p8/*.ts`)는
 * 진입 파일이 import 한다.
 *
 * `import.meta.glob(…, { import: 'default' })` 로 찾지 않고 한 줄씩 적는다(2026-12-12 — ADR 0025 갱신): glob 이 만드는
 * `import(…).then((m) => m.default)` 는 번들러가 어느 export 를 쓰는지 알 수 없어, 진입 모듈이 시험·다른 페이지용으로
 * 내보낸 것(로그인 그리기 함수 포함) 전부가 공개 번들에 남았다. 구조 분해(`({ default })`)로 받으면 default 에서 닿는
 * 것만 남는다. 새 진입 파일은 여기에 한 줄 더한다 — test/pager.test.ts 가 `src/pages/p*_*.ts` 와 대조한다.
 */
const FOUND: Record<string, PageLoader> = {
  '../pages/p1_market.ts': () => import('../pages/p1_market').then(({ default: m }) => m),
  '../pages/p2_board.ts': () => import('../pages/p2_board').then(({ default: m }) => m),
  '../pages/p3_diag.ts': () => import('../pages/p3_diag').then(({ default: m }) => m),
  '../pages/p4_flows.ts': () => import('../pages/p4_flows').then(({ default: m }) => m),
  '../pages/p5_filings.ts': () => import('../pages/p5_filings').then(({ default: m }) => m),
  '../pages/p6_macro.ts': () => import('../pages/p6_macro').then(({ default: m }) => m),
  '../pages/p7_trade.ts': () => import('../pages/p7_trade').then(({ default: m }) => m),
  '../pages/p8_stock.ts': () => import('../pages/p8_stock').then(({ default: m }) => m),
  '../pages/p9_themes.ts': () => import('../pages/p9_themes').then(({ default: m }) => m),
  '../pages/p10_etf.ts': () => import('../pages/p10_etf').then(({ default: m }) => m),
  '../pages/p11_rules.ts': () => import('../pages/p11_rules').then(({ default: m }) => m),
  '../pages/p12_journal.ts': () => import('../pages/p12_journal').then(({ default: m }) => m),
  '../pages/p13_ops.ts': () => import('../pages/p13_ops').then(({ default: m }) => m),
};

export function pageLoaders(found: Record<string, () => Promise<PageModule>> = FOUND): Map<number, PageLoader> {
  const out = new Map<number, PageLoader>();
  for (const [path, load] of Object.entries(found)) {
    const m = /\/p(\d+)_[a-z0-9_]+\.ts$/.exec(path);
    if (m?.[1]) out.set(Number(m[1]), load);
  }
  return out;
}

export function pageDef(n: number): PageDef | undefined {
  return PAGES.find((p) => p.n === n);
}
