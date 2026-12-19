import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { CalendarOutlined } from "@ant-design/icons";
import { Alert, Button, Empty, InputNumber, Spin, Tag } from "antd";
import api, { readApiError, type UserRole } from "../../shared/api/client";
import type { Timetable } from "../../shared/api/api-types";
import {
  DAY_COLUMNS,
  DEFAULT_NUM_WEEKS,
  DEFAULT_SEMESTER_LABEL,
  MAX_PERIODS_PER_DAY,
  formatWeeks,
} from "../../shared/api/queryClient";
import { useAuth } from "../auth/AuthContext";

const dayNames: Record<number, string> = {
  2: "Thứ hai",
  3: "Thứ ba",
  4: "Thứ tư",
  5: "Thứ năm",
  6: "Thứ sáu",
  7: "Thứ bảy",
};

function addDaysIso(isoDate: string | undefined, offsetDays: number): string {
  if (!isoDate) return "";
  const [y, m, d] = isoDate.split("-").map(Number);
  if (!y || !m || !d) return "";
  const dt = new Date(Date.UTC(y, m - 1, d + offsetDays));
  return dt.toISOString().slice(0, 10);
}

export default function TimetablePage({ role }: { role: UserRole }) {
  const { user } = useAuth();
  const [week, setWeek] = useState<number>();
  const isLecturer = role === "LECTURER";

  const timetableQuery = useQuery({
    queryKey: ["timetable", role, user?.userId, week ?? "default"],
    enabled: Boolean(user?.userId),
    queryFn: async () => {
      const path = isLecturer ? "/lecturers/me/timetable" : "/students/me/timetable";
      const response = await api.get<Timetable>(path, {
        params: week !== undefined ? { week } : undefined,
      });
      return response.data;
    },
  });

  useEffect(() => {
    if (week === undefined && timetableQuery.data) {
      setWeek(timetableQuery.data.week ?? timetableQuery.data.currentWeek ?? 1);
    }
  }, [timetableQuery.data, week]);

  const numWeeks = timetableQuery.data?.numWeeks ?? DEFAULT_NUM_WEEKS;
  const activeWeek = week ?? timetableQuery.data?.week ?? 1;

  function changeWeek(nextWeek: number) {
    setWeek(Math.min(numWeeks, Math.max(1, nextWeek)));
  }

  const entries = timetableQuery.data?.items ?? [];
  const timetableError = readApiError(timetableQuery.error);
  const weekStartDate = timetableQuery.data?.weekStartDate;

  return (
    <>
      <div className="feature-toolbar" style={{ justifyContent: "space-between" }}>
        <Tag icon={<CalendarOutlined />} color="processing">
          {DEFAULT_SEMESTER_LABEL}
        </Tag>
        <div className="week-control">
          <Button
            aria-label="Tuần trước"
            disabled={activeWeek <= 1}
            onClick={() => changeWeek(activeWeek - 1)}
          >
            ‹
          </Button>
          <InputNumber
            aria-label="Tuần"
            min={1}
            max={numWeeks}
            value={activeWeek}
            onChange={(value) => value && changeWeek(value)}
          />
          <Button
            aria-label="Tuần sau"
            disabled={activeWeek >= numWeeks}
            onClick={() => changeWeek(activeWeek + 1)}
          >
            ›
          </Button>
          <Button onClick={() => setWeek(timetableQuery.data?.currentWeek ?? 1)}>
            Tuần hiện tại
          </Button>
        </div>
      </div>

      {timetableQuery.isLoading && (
        <div className="feature-loading">
          <Spin />
        </div>
      )}

      {timetableQuery.isError && (
        <Alert
          type="error"
          showIcon
          message={
            timetableError?.error === "INVALID_WEEK"
              ? `Tuần đã chọn nằm ngoài phạm vi 1..${numWeeks} của học kỳ.`
              : isLecturer
                ? "Không tải được lịch giảng dạy."
                : "Không tải được thời khóa biểu."
          }
          action={
            <Button size="small" onClick={() => void timetableQuery.refetch()}>
              Thử lại
            </Button>
          }
        />
      )}

      {!timetableQuery.isLoading && !timetableQuery.isError && !entries.length && (
        <div className="feature-empty">
          <Empty
            description={
              isLecturer
                ? "Không có tiết giảng dạy trong tuần này."
                : "Không có lịch học trong tuần này."
            }
          />
        </div>
      )}

      {!timetableQuery.isLoading && !timetableQuery.isError && entries.length > 0 && (
        <div className="timetable-scroll">
          <div className="timetable-grid">
            <div className="timetable-corner">Tiết</div>
            {DAY_COLUMNS.map((day, index) => (
              <div
                className="timetable-day"
                key={day}
                style={{ gridColumn: index + 2 }}
              >
                <strong>{dayNames[day]}</strong>
                <span>{addDaysIso(weekStartDate, day - 2)}</span>
              </div>
            ))}
            {Array.from({ length: MAX_PERIODS_PER_DAY }, (_, index) => (
              <div
                className="timetable-period"
                key={index + 1}
                style={{ gridColumn: 1, gridRow: index + 2 }}
              >
                {index + 1}
              </div>
            ))}
            {entries
              .filter((entry) =>
                (DAY_COLUMNS as readonly number[]).includes(entry.dayOfWeek),
              )
              .map((entry, index) => {
                const start = Math.max(1, Math.min(MAX_PERIODS_PER_DAY, entry.startPeriod));
                const end = Math.max(start, Math.min(MAX_PERIODS_PER_DAY, entry.endPeriod));
                return (
                  <article
                    className="timetable-event"
                    key={`${entry.sectionCode}-${entry.dayOfWeek}-${start}-${index}`}
                    style={{
                      gridColumn:
                        (DAY_COLUMNS as readonly number[]).indexOf(entry.dayOfWeek) + 2,
                      gridRow: `${start + 1} / span ${end - start + 1}`,
                    }}
                  >
                    <strong>{entry.sectionCode}</strong>
                    <span>{entry.subjectName}</span>
                    <span>
                      Tiết {entry.startPeriod}-{entry.endPeriod} · {entry.roomCode}
                    </span>
                    <span>
                      Tuần {formatWeeks(entry.startWeek, entry.endWeek, entry.weekType)}
                    </span>
                    {!isLecturer && entry.lecturerName && <span>GV: {entry.lecturerName}</span>}
                  </article>
                );
              })}
          </div>
        </div>
      )}
    </>
  );
}
