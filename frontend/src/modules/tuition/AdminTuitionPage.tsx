import { useState } from "react";
import { CalendarOutlined, EditOutlined, PlusOutlined, SyncOutlined } from "@ant-design/icons";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Alert,
  App,
  Button,
  Card,
  Empty,
  Form,
  Input,
  InputNumber,
  Modal,
  Popconfirm,
  Select,
  Space,
  Statistic,
  Table,
  Tabs,
  Tag,
} from "antd";
import type { ColumnsType } from "antd/es/table";
import type {
  InvoiceStatus,
  TuitionInvoice,
  TuitionRate,
  TuitionRateCreateRequest,
  TuitionRateOptions,
} from "../../shared/api/api-types";
import { readApiError } from "../../shared/api/client";
import { DEFAULT_SEMESTER_LABEL } from "../../shared/api/queryClient";
import { useDebouncedValue } from "../../shared/hooks/useDebouncedValue";
import {
  createTuitionRate,
  deleteTuitionRate,
  fetchAdminTuitionInvoices,
  fetchTuitionRateOptions,
  fetchTuitionRates,
  fetchTuitionSummary,
  generateTuitionInvoices,
  updateTuitionRate,
} from "./tuitionApi";

const statusLabels: Record<InvoiceStatus, { label: string; color: string }> = {
  UNPAID: { label: "Chưa thanh toán", color: "warning" },
  PAID: { label: "Đã thanh toán", color: "success" },
  CANCELLED: { label: "Đã hủy", color: "default" },
};

function formatVnd(amount: number): string {
  return `${amount.toLocaleString("vi-VN")} ₫`;
}

function errorText(error: unknown): string {
  const body = readApiError(error);
  const details = body?.details?.map((item) => item.message).filter(Boolean).join("; ");
  return details || body?.message || "Thao tác chưa thành công. Vui lòng thử lại.";
}

export default function AdminTuitionPage() {
  const { message } = App.useApp();
  const queryClient = useQueryClient();
  const [invoicePage, setInvoicePage] = useState(1);
  const [studentCode, setStudentCode] = useState("");
  const debouncedStudentCode = useDebouncedValue(studentCode);
  const [statusFilter, setStatusFilter] = useState<InvoiceStatus>();
  const [rateModalOpen, setRateModalOpen] = useState(false);
  const [editingRate, setEditingRate] = useState<TuitionRate>();
  const [selectedRateId, setSelectedRateId] = useState<number>();

  const summaryQuery = useQuery({
    queryKey: ["tuition", "summary"],
    queryFn: fetchTuitionSummary,
  });

  const invoicesQuery = useQuery({
    queryKey: ["tuition", "invoices", invoicePage, statusFilter, debouncedStudentCode],
    queryFn: () =>
      fetchAdminTuitionInvoices({
        status: statusFilter,
        studentCode: debouncedStudentCode.trim() || undefined,
        page: invoicePage,
        size: 10,
      }),
  });

  const ratesQuery = useQuery({
    queryKey: ["tuition", "rates"],
    queryFn: fetchTuitionRates,
  });

  const rateOptionsQuery = useQuery<TuitionRateOptions>({
    queryKey: ["tuition", "rate-options"],
    queryFn: fetchTuitionRateOptions,
  });

  const generateMutation = useMutation({
    mutationFn: () => generateTuitionInvoices({}),
    onSuccess: async (result) => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["tuition", "summary"] }),
        queryClient.invalidateQueries({ queryKey: ["tuition", "invoices"] }),
      ]);
      message.success(result.message);
    },
    onError: (error: unknown) => message.error(errorText(error)),
  });

  const createRateMutation = useMutation({
    mutationFn: (values: TuitionRateCreateRequest) => createTuitionRate(values),
    onSuccess: async () => {
      setRateModalOpen(false);
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["tuition", "rates"] }),
        queryClient.invalidateQueries({ queryKey: ["tuition", "invoices"] }),
      ]);
      message.success("Đã thêm đơn giá học phí.");
    },
    onError: (error: unknown) => message.error(errorText(error)),
  });

  const updateRateMutation = useMutation({
    mutationFn: ({ rateId, values }: { rateId: number; values: TuitionRateCreateRequest }) =>
      updateTuitionRate(rateId, values),
    onSuccess: async () => {
      setRateModalOpen(false);
      setEditingRate(undefined);
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["tuition", "rates"] }),
        queryClient.invalidateQueries({ queryKey: ["tuition", "invoices"] }),
      ]);
      message.success("Đã cập nhật đơn giá học phí.");
    },
    onError: (error: unknown) => message.error(errorText(error)),
  });

  const deleteRateMutation = useMutation({
    mutationFn: deleteTuitionRate,
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["tuition", "rates"] }),
        queryClient.invalidateQueries({ queryKey: ["tuition", "invoices"] }),
      ]);
      message.success("Đã xóa đơn giá học phí.");
    },
    onError: (error: unknown) => message.error(errorText(error)),
  });

  const summary = summaryQuery.data;
  const selectedRate = ratesQuery.data?.find((rate) => rate.id === selectedRateId);
  const activeMajors = rateOptionsQuery.data?.majors ?? [];
  const editingMajorIsLegacy =
    !!editingRate?.major && !activeMajors.includes(editingRate.major);
  const majorOptions = [
    ...(editingMajorIsLegacy && editingRate?.major
      ? [
          {
            value: editingRate.major,
            label: `${editingRate.major} (không còn trong hồ sơ sinh viên)`,
            disabled: true,
          },
        ]
      : []),
    ...activeMajors.map((major) => ({ value: major, label: major })),
  ];

  const invoiceColumns: ColumnsType<TuitionInvoice> = [
    {
      title: "MSSV",
      dataIndex: "studentCode",
      key: "studentCode",
      width: 120,
      render: (value: string | null) => <strong>{value ?? "—"}</strong>,
    },
    { title: "Họ và tên", dataIndex: "studentName", key: "studentName" },
    { title: "Khóa", dataIndex: "cohort", key: "cohort", width: 80 },
    { title: "Ngành", dataIndex: "major", key: "major", width: 170 },
    {
      title: "Tổng học phí",
      dataIndex: "totalTuition",
      key: "totalTuition",
      width: 150,
      align: "right",
      render: (val: number) => formatVnd(val),
    },
    {
      title: "Phải nộp",
      dataIndex: "amountDue",
      key: "amountDue",
      width: 150,
      align: "right",
      render: (val: number) => <strong>{formatVnd(val)}</strong>,
    },
    {
      title: "Đã nộp",
      dataIndex: "amountPaid",
      key: "amountPaid",
      width: 150,
      align: "right",
      render: (val: number) => formatVnd(val),
    },
    {
      title: "Còn nợ",
      dataIndex: "balance",
      key: "balance",
      width: 150,
      align: "right",
      render: (val: number) => <strong>{formatVnd(val)}</strong>,
    },
    {
      title: "Trạng thái",
      dataIndex: "status",
      key: "status",
      width: 130,
      render: (status: InvoiceStatus, row) => (
        <Space size={4}>
          <Tag color={statusLabels[status]?.color}>{statusLabels[status]?.label ?? status}</Tag>
          {row.isStale && <Tag color="orange">Cần tính lại</Tag>}
        </Space>
      ),
    },
  ];

  const rateColumns: ColumnsType<TuitionRate> = [
    {
      title: "Khóa áp dụng",
      dataIndex: "cohort",
      key: "cohort",
      width: 130,
      render: (val: string | null) => val || <Tag>Mọi khóa</Tag>,
    },
    {
      title: "Ngành áp dụng",
      dataIndex: "major",
      key: "major",
      render: (val: string | null) => val || <Tag>Mọi ngành</Tag>,
    },
    {
      title: "Đơn giá / TCHP",
      dataIndex: "pricePerCredit",
      key: "pricePerCredit",
      width: 160,
      align: "right",
      render: (val: number) => <strong>{formatVnd(val)}</strong>,
    },
    {
      title: "Hiệu lực",
      key: "effective",
      width: 210,
      render: (_, row) => `${row.effectiveFrom} → ${row.effectiveTo ?? "Không giới hạn"}`,
    },
    { title: "Mô tả", dataIndex: "description", key: "description" },
    {
      title: "Thao tác",
      key: "actions",
      width: 100,
      render: (_, row) => (
        <Popconfirm
          title="Xóa đơn giá này?"
          okText="Xóa"
          cancelText="Hủy"
          onConfirm={() => deleteRateMutation.mutateAsync(row.id)}
        >
          <Button danger size="small">
            Xóa
          </Button>
        </Popconfirm>
      ),
    },
  ];

  return (
    <div style={{ display: "grid", gridTemplateColumns: "minmax(0, 1fr)", gap: 16 }}>
      <div className="feature-toolbar" style={{ justifyContent: "space-between" }}>
        <Tag icon={<CalendarOutlined />} color="processing">
          {DEFAULT_SEMESTER_LABEL}
        </Tag>
        <Button
          type="primary"
          icon={<SyncOutlined />}
          loading={generateMutation.isPending}
          onClick={() => generateMutation.mutate()}
        >
          Lập/cập nhật hóa đơn
        </Button>
      </div>

      {(summaryQuery.isError || invoicesQuery.isError || ratesQuery.isError) && (
        <Alert
          type="error"
          showIcon
          message="Không tải được đầy đủ dữ liệu quản lý học phí."
          action={
            <Button
              size="small"
              onClick={() => {
                void summaryQuery.refetch();
                void invoicesQuery.refetch();
                void ratesQuery.refetch();
              }}
            >
              Thử lại
            </Button>
          }
        />
      )}

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
          gap: 12,
        }}
      >
        <Card>
          <Statistic title="Số hóa đơn" value={summary?.totalInvoices ?? 0} />
        </Card>
        <Card>
          <Statistic title="Phải thu" value={formatVnd(summary?.totalAmountDue ?? 0)} />
        </Card>
        <Card>
          <Statistic title="Đã thu" value={formatVnd(summary?.totalAmountPaid ?? 0)} />
        </Card>
        <Card>
          <Statistic
            title="Còn nợ"
            value={formatVnd(summary?.totalBalance ?? 0)}
            valueStyle={{ color: (summary?.totalBalance ?? 0) > 0 ? "#a6192e" : "#38745e" }}
          />
        </Card>
      </div>

      <Tabs
        items={[
          {
            key: "invoices",
            label: "Hóa đơn",
            children: (
              <Card styles={{ body: { padding: 0 } }}>
                <div style={{ padding: 16, display: "flex", gap: 12, flexWrap: "wrap" }}>
                  <Input.Search
                    allowClear
                    placeholder="Tìm theo MSSV"
                    style={{ maxWidth: 260 }}
                    value={studentCode}
                    onChange={(event) => {
                      setStudentCode(event.target.value);
                      setInvoicePage(1);
                    }}
                  />
                  <Select
                    allowClear
                    placeholder="Lọc trạng thái"
                    style={{ minWidth: 180 }}
                    value={statusFilter}
                    options={Object.entries(statusLabels).map(([value, meta]) => ({
                      value,
                      label: meta.label,
                    }))}
                    onChange={(value) => {
                      setStatusFilter(value);
                      setInvoicePage(1);
                    }}
                  />
                </div>
                <Table<TuitionInvoice>
                  rowKey="id"
                  size="small"
                  loading={invoicesQuery.isLoading}
                  columns={invoiceColumns}
                  dataSource={invoicesQuery.data?.items ?? []}
                  scroll={{ x: 1000 }}
                  pagination={{
                    current: invoicePage,
                    pageSize: 10,
                    total: invoicesQuery.data?.totalItems ?? 0,
                    showSizeChanger: false,
                  }}
                  onChange={(pagination) => setInvoicePage(pagination.current ?? 1)}
                  locale={{ emptyText: <Empty description="Chưa có hóa đơn học phí." /> }}
                />
              </Card>
            ),
          },
          {
            key: "rates",
            label: `Đơn giá (${ratesQuery.data?.length ?? 0})`,
            children: (
              <Card styles={{ body: { padding: 0 } }}>
                <div
                  style={{
                    padding: 16,
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    gap: 12,
                    flexWrap: "wrap",
                  }}
                >
                  <Space wrap>
                    <Select
                      aria-label="Chọn đơn giá cần sửa"
                      placeholder="Chọn đơn giá cần sửa"
                      style={{ width: 380, maxWidth: "100%" }}
                      value={selectedRateId}
                      loading={ratesQuery.isLoading}
                      options={(ratesQuery.data ?? []).map((rate) => ({
                        value: rate.id,
                        label: `${rate.cohort ?? "Mọi khóa"} · ${rate.major ?? "Mọi ngành"} · ${formatVnd(rate.pricePerCredit)}/TCHP`,
                      }))}
                      onChange={setSelectedRateId}
                    />
                    <Button
                      icon={<EditOutlined />}
                      disabled={!selectedRate || rateOptionsQuery.isLoading || rateOptionsQuery.isError}
                      onClick={() => {
                        if (!selectedRate) return;
                        setEditingRate(selectedRate);
                        setRateModalOpen(true);
                      }}
                    >
                      Sửa
                    </Button>
                  </Space>
                  <Button
                    type="primary"
                    icon={<PlusOutlined />}
                    disabled={rateOptionsQuery.isLoading || rateOptionsQuery.isError}
                    onClick={() => {
                      setEditingRate(undefined);
                      setRateModalOpen(true);
                    }}
                  >
                    Thêm mức
                  </Button>
                </div>
                {rateOptionsQuery.isError && (
                  <Alert
                    type="error"
                    showIcon
                    message="Không tải được danh sách ngành."
                    action={
                      <Button size="small" onClick={() => void rateOptionsQuery.refetch()}>
                        Thử lại
                      </Button>
                    }
                    style={{ margin: "0 16px 16px" }}
                  />
                )}
                <Table<TuitionRate>
                  rowKey="id"
                  size="small"
                  loading={ratesQuery.isLoading}
                  columns={rateColumns}
                  dataSource={ratesQuery.data ?? []}
                  pagination={false}
                  scroll={{ x: 860 }}
                />
              </Card>
            ),
          },
        ]}
      />

      <Modal
        title={editingRate ? "Sửa đơn giá học phí" : "Thêm đơn giá học phí"}
        open={rateModalOpen}
        onCancel={() => {
          setRateModalOpen(false);
          setEditingRate(undefined);
        }}
        footer={null}
        destroyOnHidden
      >
        {editingMajorIsLegacy && (
          <Alert
            type="warning"
            showIcon
            message="Ngành của mức này không còn trong hồ sơ sinh viên. Hãy chọn một ngành hợp lệ trước khi lưu."
            style={{ marginBottom: 16 }}
          />
        )}
        {rateOptionsQuery.isError ? (
          <Alert
            type="error"
            showIcon
            message="Không tải được danh sách ngành."
            action={
              <Button size="small" onClick={() => void rateOptionsQuery.refetch()}>
                Thử lại
              </Button>
            }
          />
        ) : (
          <Form<TuitionRateCreateRequest>
            key={editingRate?.id ?? "new"}
            layout="vertical"
            initialValues={
              editingRate
                ? {
                    cohort: editingRate.cohort,
                    major: editingRate.major,
                    pricePerCredit: editingRate.pricePerCredit,
                    description: editingRate.description,
                  }
                : undefined
            }
            onFinish={(values) =>
              editingRate
                ? updateRateMutation.mutate({ rateId: editingRate.id, values })
                : createRateMutation.mutate(values)
            }
          >
            <Form.Item label="Khóa (để trống = áp dụng mọi khóa)" name="cohort">
              <Input placeholder="Ví dụ: K66" />
            </Form.Item>
            <Form.Item
              label={`Ngành (${activeMajors.length} ngành trong hồ sơ sinh viên)`}
              name="major"
            >
              <Select
                allowClear
                placeholder="Mọi ngành"
                options={majorOptions}
                showSearch
                optionFilterProp="label"
              />
            </Form.Item>
            <Form.Item
              label="Đơn giá mỗi TCHP (VND)"
              name="pricePerCredit"
              rules={[{ required: true, message: "Nhập đơn giá" }]}
            >
              <InputNumber min={1000} step={50000} style={{ width: "100%" }} />
            </Form.Item>
            <Form.Item label="Mô tả" name="description">
              <Input />
            </Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              block
              loading={createRateMutation.isPending || updateRateMutation.isPending}
            >
              {editingRate ? "Lưu thay đổi" : "Thêm mức"}
            </Button>
          </Form>
        )}
      </Modal>
    </div>
  );
}
