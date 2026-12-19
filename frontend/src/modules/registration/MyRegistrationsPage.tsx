import { useMemo } from "react";
import { CalendarOutlined } from "@ant-design/icons";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { App, Alert, Button, Card, Empty, Progress, Spin, Tag, message } from "antd";
import api, { readApiError, requireItems } from "../../shared/api/client";
import type { ItemList, Registration } from "../../shared/api/api-types";
import { DEFAULT_SEMESTER_LABEL, formatWeeks } from "../../shared/api/queryClient";
import { useAuth } from "../auth/AuthContext";

const MIN_CREDITS = 12;
const MAX_CREDITS = 24;
const days: Record<number, string> = {
  2: "Thứ hai",
  3: "Thứ ba",
  4: "Thứ tư",
  5: "Thứ năm",
  6: "Thứ sáu",
  7: "Thứ bảy",
};

function serverDetails(error: unknown) {
  const body = readApiError(error);
  return body?.details?.map((detail) => detail.message).filter(Boolean) ?? [];
}

export default function MyRegistrationsPage() {
  const { modal } = App.useApp();
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [messageApi, contextHolder] = message.useMessage();

  const registrationsQuery = useQuery({
    queryKey: ["registrations", user?.userId],
    enabled: Boolean(user?.userId),
    queryFn: async () =>
      requireItems<Registration>((await api.get<ItemList<Registration>>("/registrations/me")).data),
  });
  const registrations = registrationsQuery.data ?? [];
  const totalCredits = useMemo(
    () =>
      registrations.reduce(
        (total, registration) => total + registration.section.subject.credits,
        0,
      ),
    [registrations],
  );
  const progressPercent = Math.min(100, Math.round((totalCredits / MAX_CREDITS) * 100));

  const cancelMutation = useMutation({
    mutationFn: (registrationId: number) => api.delete(`/registrations/${registrationId}`),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["registrations"] }),
        queryClient.invalidateQueries({ queryKey: ["sections"] }),
        queryClient.invalidateQueries({ queryKey: ["timetable"] }),
        queryClient.invalidateQueries({ queryKey: ["tuition"] }),
      ]);
      messageApi.success("Đã hủy đăng ký lớp.");
    },
    onError: (error: unknown) => {
      const body = readApiError(error);
      const details = serverDetails(error);
      const messages: Record<string, string> = {
        FORBIDDEN: "Bạn không có quyền hủy đăng ký này.",
        NOT_FOUND: "Không tìm thấy bản ghi đăng ký. Danh sách có thể đã thay đổi.",
        CREDIT_LIMIT_BELOW_MIN:
          "Không thể hủy vì số tín chỉ sẽ thấp hơn mức tối thiểu của học kỳ (12 TC).",
      };
      messageApi.error(
        [
          messages[body?.error ?? ""] ?? "Không thể hủy đăng ký.",
          details.length ? details.join("; ") : body?.message,
        ]
          .filter(Boolean)
          .join(" "),
      );
    },
  });

  function confirmCancellation(registration: Registration) {
    modal.confirm({
      title: "Hủy đăng ký lớp?",
      content: `${registration.section.subject.name} · ${registration.section.sectionCode}`,
      okText: "Hủy đăng ký",
      okButtonProps: { danger: true },
      cancelText: "Giữ đăng ký",
      onOk: () => cancelMutation.mutateAsync(registration.id),
    });
  }

  return (
    <>
      {contextHolder}
      <div className="feature-toolbar">
        <Tag icon={<CalendarOutlined />} color="processing">
          {DEFAULT_SEMESTER_LABEL}
        </Tag>
      </div>
      {!registrationsQuery.isLoading && !registrationsQuery.isError && (
        <Card className="registration-summary-card">
          <div className="registration-summary-stats">
            <strong className="registration-summary-credit">{totalCredits} tín chỉ</strong>
            <span>{registrations.length} lớp đã đăng ký</span>
          </div>
          <div className="registration-credit-progress">
            <Progress
              percent={progressPercent}
              strokeColor={totalCredits > MAX_CREDITS ? "#c2410c" : "#38745e"}
              showInfo={false}
            />
            <span>
              {totalCredits < MIN_CREDITS
                ? `Còn thiếu ${MIN_CREDITS - totalCredits} tín chỉ tối thiểu`
                : totalCredits >= MAX_CREDITS
                  ? "Đã đạt mức tối đa 24 tín chỉ"
                  : `Còn ${MAX_CREDITS - totalCredits} tín chỉ có thể đăng ký`}
            </span>
          </div>
          <Tag color={totalCredits < MIN_CREDITS ? "warning" : "success"}>
            {MIN_CREDITS}–{MAX_CREDITS} tín chỉ/kỳ
          </Tag>
        </Card>
      )}
      {registrationsQuery.isLoading && (
        <div className="feature-loading">
          <Spin />
        </div>
      )}
      {registrationsQuery.isError && (
        <Alert
          type="error"
          showIcon
          message="Không tải được danh sách lớp đã đăng ký."
          action={
            <Button size="small" onClick={() => void registrationsQuery.refetch()}>
              Thử lại
            </Button>
          }
        />
      )}
      {registrationsQuery.data?.length === 0 && (
        <div className="feature-empty">
          <Empty description="Chưa có lớp đã đăng ký trong học kỳ này." />
        </div>
      )}
      <div className="registration-list">
        {registrations.map((registration) => {
          const section = registration.section;
          return (
            <Card key={registration.id} className="registration-card">
              <div className="registration-card-main">
                <div>
                  <div className="section-card-top">
                    <span className="section-code">{section.sectionCode}</span>
                    <Tag color="blue">{section.subject.credits} tín chỉ</Tag>
                  </div>
                  <h3>{section.subject.name}</h3>
                  <p className="section-subtitle">{section.subject.subjectCode}</p>
                  <div className="section-details">
                    <span>
                      {days[section.dayOfWeek] ?? `Thứ ${section.dayOfWeek}`} · Tiết{" "}
                      {section.startPeriod}-{section.endPeriod} · Phòng {section.room.roomCode}
                    </span>
                    <span>
                      Tuần {formatWeeks(section.startWeek, section.endWeek, section.weekType)}
                    </span>
                    <span>GV: {section.lecturer.fullName}</span>
                  </div>
                </div>
                <Button
                  danger
                  loading={cancelMutation.isPending && cancelMutation.variables === registration.id}
                  onClick={() => confirmCancellation(registration)}
                >
                  Hủy đăng ký
                </Button>
              </div>
            </Card>
          );
        })}
      </div>
    </>
  );
}
