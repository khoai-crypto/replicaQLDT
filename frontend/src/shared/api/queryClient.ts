import { QueryClient } from "@tanstack/react-query";
import type { WeekType } from "./api-types";

export const DEFAULT_SEMESTER_CODE = "2026.2";
export const DEFAULT_SEMESTER_NAME = "Học kỳ 2 năm học 2026-2027";
export const DEFAULT_SEMESTER_LABEL = `${DEFAULT_SEMESTER_CODE} · ${DEFAULT_SEMESTER_NAME}`;
export const DEFAULT_NUM_WEEKS = 20;
export const MAX_PERIODS_PER_DAY = 10;
export const DAY_COLUMNS = [2, 3, 4, 5, 6, 7] as const;

export const WEEK_TYPE_OPTIONS: Array<{ value: WeekType; label: string }> = [
  { value: "ALL", label: "Hàng tuần" },
  { value: "ODD", label: "Tuần lẻ (tuần học tuần nghỉ)" },
  { value: "EVEN", label: "Tuần chẵn (tuần nghỉ tuần học)" },
];

export function formatWeeks(startWeek: number, endWeek: number, weekType?: WeekType): string {
  const base = `${startWeek}-${endWeek}`;
  if (weekType === "ODD") return `${base} (lẻ)`;
  if (weekType === "EVEN") return `${base} (chẵn)`;
  return base;
}

export function activeWeeksOf(
  startWeek: number,
  endWeek: number,
  weekType: WeekType = "ALL",
): Set<number> {
  const result = new Set<number>();
  for (let w = startWeek; w <= endWeek; w += 1) {
    if (
      weekType === "ALL" ||
      (weekType === "ODD" && w % 2 === 1) ||
      (weekType === "EVEN" && w % 2 === 0)
    ) {
      result.add(w);
    }
  }
  return result;
}

export function weeksOverlap(
  aStart: number,
  aEnd: number,
  aType: WeekType | undefined,
  bStart: number,
  bEnd: number,
  bType: WeekType | undefined,
): boolean {
  const setA = activeWeeksOf(aStart, aEnd, aType ?? "ALL");
  const setB = activeWeeksOf(bStart, bEnd, bType ?? "ALL");
  for (const w of setA) {
    if (setB.has(w)) return true;
  }
  return false;
}

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
      staleTime: 15_000,
    },
  },
});
