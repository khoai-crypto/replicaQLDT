import api, { requireItems } from "../../shared/api/client";
import type {
  InvoiceGenerateRequest,
  InvoiceGenerateResult,
  InvoiceStatus,
  ItemList,
  Page,
  PaymentCreateRequest,
  Receipt,
  TuitionInvoice,
  TuitionRate,
  TuitionRateCreateRequest,
  TuitionRateOptions,
  TuitionRateUpdateRequest,
  TuitionSummary,
} from "../../shared/api/api-types";

export async function fetchMyTuition(): Promise<TuitionInvoice> {
  return (await api.get<TuitionInvoice>("/tuition/me")).data;
}

export async function submitTuitionPayment(request: PaymentCreateRequest): Promise<Receipt> {
  return (await api.post<Receipt>("/tuition/me/payments", request)).data;
}

export async function fetchMyReceipts(): Promise<Receipt[]> {
  const response = await api.get<ItemList<Receipt>>("/receipts/me");
  return requireItems<Receipt>(response.data);
}

export async function fetchReceiptDetail(receiptId: number): Promise<Receipt> {
  return (await api.get<Receipt>(`/receipts/${receiptId}`)).data;
}

export async function downloadReceiptPdf(receiptId: number, receiptNo: string): Promise<void> {
  const response = await api.get<Blob>(`/receipts/${receiptId}/pdf`, {
    responseType: "blob",
  });
  const url = URL.createObjectURL(response.data);
  const link = document.createElement("a");
  link.href = url;
  link.download = `${receiptNo || `receipt-${receiptId}`}.pdf`;
  document.body.append(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 0);
}

export async function fetchTuitionRates(): Promise<TuitionRate[]> {
  const response = await api.get<ItemList<TuitionRate>>("/admin/tuition-rates");
  return requireItems<TuitionRate>(response.data);
}

export async function fetchTuitionRateOptions(): Promise<TuitionRateOptions> {
  return (await api.get<TuitionRateOptions>("/admin/tuition-rates/options")).data;
}

export async function createTuitionRate(request: TuitionRateCreateRequest): Promise<TuitionRate> {
  return (await api.post<TuitionRate>("/admin/tuition-rates", request)).data;
}

export async function updateTuitionRate(
  rateId: number,
  request: TuitionRateUpdateRequest,
): Promise<TuitionRate> {
  return (await api.put<TuitionRate>(`/admin/tuition-rates/${rateId}`, request)).data;
}

export async function deleteTuitionRate(rateId: number): Promise<void> {
  await api.delete(`/admin/tuition-rates/${rateId}`);
}

export async function generateTuitionInvoices(
  request: InvoiceGenerateRequest = {},
): Promise<InvoiceGenerateResult> {
  return (await api.post<InvoiceGenerateResult>("/admin/tuition/invoices/generate", request)).data;
}

export async function fetchAdminTuitionInvoices(params: {
  status?: InvoiceStatus;
  studentCode?: string;
  page?: number;
  size?: number;
}): Promise<Page<TuitionInvoice>> {
  return (await api.get<Page<TuitionInvoice>>("/admin/tuition/invoices", { params })).data;
}

export async function fetchTuitionSummary(): Promise<TuitionSummary> {
  return (await api.get<TuitionSummary>("/admin/tuition/reports/summary")).data;
}
