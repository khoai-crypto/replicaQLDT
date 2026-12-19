import { CalendarOutlined, SearchOutlined } from "@ant-design/icons";
import { useQuery } from "@tanstack/react-query";
import { Alert, Button, Card, Empty, Input, Spin, Table, Tabs, Tag } from "antd";
import type { ColumnsType } from "antd/es/table";
import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import api, { requireItems } from "../../shared/api/client";
import type {
  ItemList,
  Section,
  SectionStudent,
  SectionStudentList,
} from "../../shared/api/api-types";
import { DEFAULT_SEMESTER_LABEL, formatWeeks } from "../../shared/api/queryClient";
import { SectionAttendancePage, SectionGradebookPage } from "./AcademicRecordsPages";
import { useAuth } from "../auth/AuthContext";

function fetchSectionRoster(sectionId: number) {
  return api
    .get<SectionStudentList>(`/sections/${sectionId}/students`)
    .then(({ data }) => data);
}

export function LecturerSectionsPage() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [search, setSearch] = useState("");
  const sectionsQuery = useQuery({
    queryKey: ["lecturer-sections", user?.userId],
    enabled: Boolean(user?.userId),
    staleTime: 0,
    queryFn: async () =>
      requireItems<Section>((await api.get<ItemList<Section>>("/lecturers/me/sections")).data),
  });
  const filteredSections = useMemo(() => {
    const normalize = (value: string) =>
      value
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .replace(/đ/gi, "d")
        .toLocaleLowerCase("vi");
    const keyword = normalize(search.trim());
    if (!keyword) return sectionsQuery.data ?? [];
    return (sectionsQuery.data ?? []).filter((section) =>
      [section.sectionCode, section.subject.subjectCode, section.subject.name].some((value) =>
        normalize(value).includes(keyword),
      ),
    );
  }, [sectionsQuery.data, search]);

  if (sectionsQuery.isLoading)
    return (
      <div className="feature-loading">
        <Spin />
      </div>
    );
  if (sectionsQuery.isError)
    return (
      <Alert
        type="error"
        showIcon
        message="Không tải được lớp phụ trách."
        action={
          <Button size="small" onClick={() => void sectionsQuery.refetch()}>
            Thử lại
          </Button>
        }
      />
    );

  return (
    <>
      <div className="feature-toolbar">
        <Tag icon={<CalendarOutlined />} color="processing">
          {DEFAULT_SEMESTER_LABEL}
        </Tag>
        <Input
          allowClear
          aria-label="Tìm lớp phụ trách"
          className="lecturer-section-search"
          placeholder="Mã lớp / mã môn / tên môn"
          prefix={<SearchOutlined />}
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
      </div>
      {!sectionsQuery.data?.length ? (
        <div className="feature-empty">
          <Empty description="Bạn chưa có lớp phụ trách trong học kỳ này." />
        </div>
      ) : !filteredSections.length ? (
        <div className="feature-empty">
          <Empty description="Không tìm thấy lớp phụ trách phù hợp." />
        </div>
      ) : (
        <div className="section-grid">
          {filteredSections.map((section) => (
            <Card className="section-card" key={section.id}>
              <div className="section-card-top">
                <span className="section-code">{section.sectionCode}</span>
              </div>
              <h3>{section.subject.name}</h3>
              <p className="section-subtitle">
                {section.subject.subjectCode} · Thứ {section.dayOfWeek} · Tiết{" "}
                {section.startPeriod}-{section.endPeriod} · Tuần{" "}
                {formatWeeks(section.startWeek, section.endWeek, section.weekType)} ·{" "}
                {section.room.roomCode}
              </p>
              <div className="section-card-action">
                <Button
                  type="primary"
                  onClick={() => navigate(`/app/sections/${section.id}/students`)}
                >
                  Danh sách, điểm danh &amp; điểm
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </>
  );
}

export function SectionRosterPage({ sectionId }: { sectionId: number }) {
  const { user } = useAuth();
  if (user?.role !== "LECTURER") return <SectionRosterTable sectionId={sectionId} />;

  return (
    <Tabs
      items={[
        {
          key: "roster",
          label: "Danh sách sinh viên",
          children: <SectionRosterTable sectionId={sectionId} />,
        },
        {
          key: "attendance",
          label: "Điểm danh",
          children: <SectionAttendancePage sectionId={sectionId} />,
        },
        {
          key: "grades",
          label: "Bảng điểm",
          children: <SectionGradebookPage sectionId={sectionId} />,
        },
      ]}
    />
  );
}

function SectionRosterTable({ sectionId }: { sectionId: number }) {
  const navigate = useNavigate();
  const { user } = useAuth();
  const rosterQuery = useQuery({
    queryKey: ["section-roster", user?.userId, sectionId],
    enabled: Boolean(user?.userId),
    staleTime: 0,
    queryFn: () => fetchSectionRoster(sectionId),
  });

  if (rosterQuery.isLoading)
    return (
      <div className="feature-loading">
        <Spin />
      </div>
    );
  if (rosterQuery.isError)
    return (
      <Alert
        type="error"
        showIcon
        message="Không tải được danh sách sinh viên của lớp."
        action={
          <Button size="small" onClick={() => void rosterQuery.refetch()}>
            Thử lại
          </Button>
        }
      />
    );

  const roster = rosterQuery.data;
  const students = roster?.items ?? [];

  const columns: ColumnsType<SectionStudent> = [
    { title: "STT", key: "index", width: 60, align: "center", render: (_, __, i) => i + 1 },
    { title: "MSSV", dataIndex: "studentCode", key: "studentCode", width: 120 },
    {
      title: "Họ và tên",
      dataIndex: "fullName",
      key: "fullName",
      render: (name: string) => <strong>{name}</strong>,
    },
    {
      title: "Email",
      dataIndex: "email",
      key: "email",
      render: (val: string | null) => val || "—",
    },
    {
      title: "Khóa",
      dataIndex: "cohort",
      key: "cohort",
      width: 90,
      render: (val: string | null) => val || "—",
    },
    {
      title: "Ngành",
      dataIndex: "major",
      key: "major",
      render: (val: string | null) => val || "—",
    },
    { title: "Thời điểm đăng ký", dataIndex: "registeredAt", key: "registeredAt", width: 185 },
  ];

  return (
    <div className="roster-page">
      <div
        style={{
          marginBottom: 16,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <div>
          <h3 style={{ margin: 0 }}>Lớp học phần: {roster?.sectionCode}</h3>
          <span style={{ color: "#6c757d" }}>
            Sĩ số hiện tại: <strong>{roster?.currentEnrollment}</strong> / {roster?.maxCapacity}{" "}
            sinh viên
          </span>
        </div>
        <Button onClick={() => navigate(-1)}>Quay lại</Button>
      </div>
      <Table<SectionStudent>
        rowKey="id"
        size="small"
        dataSource={students}
        columns={columns}
        pagination={{ pageSize: 15, showTotal: (t) => `Tổng ${t} sinh viên` }}
        locale={{ emptyText: <Empty description="Lớp chưa có sinh viên đăng ký." /> }}
      />
    </div>
  );
}
