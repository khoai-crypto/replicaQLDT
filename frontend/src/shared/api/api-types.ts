/**
 * TypeScript API definitions synchronized with contracts/openapi.yaml
 * Hệ thống Quản lý và Đăng ký Lớp (QLDT) - Nhóm 20 (Học kỳ mặc định 2026.2)
 */

// ==========================================
// 1. Core & Common Types
// ==========================================

export type UserRole = "ADMIN" | "LECTURER" | "STUDENT";
export type AccountStatus = "ACTIVE" | "LOCKED";
export type WeekType = "ALL" | "ODD" | "EVEN";

export interface ConflictRange {
  start: number;
  end: number;
}

export interface FieldError {
  field: string;
  message: string;
  type?: "STUDENT" | "ROOM" | "LECTURER" | null;
  sectionA?: string | null;
  sectionB?: string | null;
  studentCode?: string | null;
  dayOfWeek?: number | null;
  periods?: ConflictRange | null;
  weeks?: ConflictRange | null;
}

export interface ErrorResponse {
  status: number;
  error: string;
  message: string;
  details: FieldError[];
  path: string;
  timestamp: string;
}

export interface ItemList<T> {
  items: T[];
}

export interface Page<T> {
  items: T[];
  page: number;
  size: number;
  totalItems: number;
  totalPages: number;
}

// ==========================================
// 2. Authentication (UC001)
// ==========================================

export interface LoginRequest {
  username: string;
  password: string;
}

export interface UserInfo {
  userId: number;
  username: string;
  fullName: string;
  email: string | null;
  role: UserRole;
  studentCode: string | null;
  lecturerCode: string | null;
}

export interface CurrentUserResponse {
  user: UserInfo;
}

export interface AuthResponse {
  accessToken: string;
  tokenType: string;
  expiresIn: number;
  user: UserInfo;
}

// ==========================================
// 3. Catalog - References & Lookups
// ==========================================

export interface SubjectRef {
  id: number;
  subjectCode: string;
  name: string;
  credits: number;
}

export interface LecturerRef {
  id: number;
  lecturerCode: string;
  fullName: string;
}

export interface RoomRef {
  id: number;
  roomCode: string;
  building: string | null;
  capacity: number;
}

export interface Lookups {
  subjects: SubjectRef[];
  lecturers: LecturerRef[];
  rooms: RoomRef[];
}

// ==========================================
// 4. Catalog - Subjects (UC002)
// ==========================================

export interface Subject {
  id: number;
  subjectCode: string;
  name: string;
  credits: number;
  description: string | null;
  sectionCount: number;
}

export interface SubjectCreateRequest {
  subjectCode: string;
  name: string;
  credits: number;
  description?: string | null;
}

export interface SubjectUpdateRequest {
  name: string;
  credits: number;
  description?: string | null;
}

// ==========================================
// 5. Catalog - Course Sections (UC002)
// ==========================================

export interface Section {
  id: number;
  sectionCode: string;
  subject: SubjectRef;
  lecturer: LecturerRef;
  room: RoomRef;
  dayOfWeek: number; // 2 = Thứ Hai .. 7 = Thứ Bảy
  startPeriod: number; // 1 .. 10
  endPeriod: number; // 1 .. 10
  startWeek: number; // 1 .. 20
  endWeek: number; // 1 .. 20
  weekType: WeekType; // ALL | ODD | EVEN
  maxCapacity: number;
  currentEnrollment: number;
  remainingSeats: number;
  full: boolean;
  registeredByMe?: boolean | null;
}

export interface SectionCreateRequest {
  sectionCode: string;
  subjectId: number;
  lecturerId: number;
  roomId: number;
  dayOfWeek: number;
  startPeriod: number;
  endPeriod: number;
  startWeek: number;
  endWeek: number;
  weekType?: WeekType;
  maxCapacity: number;
}

export interface SectionUpdateRequest {
  subjectId: number;
  lecturerId: number;
  roomId: number;
  dayOfWeek: number;
  startPeriod: number;
  endPeriod: number;
  startWeek: number;
  endWeek: number;
  weekType?: WeekType;
  maxCapacity: number;
}

export interface SectionStudent {
  id: number;
  studentCode: string;
  fullName: string;
  email: string | null;
  cohort: string | null;
  major: string | null;
  registeredAt: string; // ISO 8601 with +07:00
}

export interface SectionStudentList {
  sectionId: number;
  sectionCode: string;
  currentEnrollment: number;
  maxCapacity: number;
  items: SectionStudent[];
}

// ==========================================
// 6. Registration (UC005, UC006)
// ==========================================

export interface RegisterRequest {
  sectionId: number;
}

export interface Registration {
  id: number;
  registeredAt: string; // ISO 8601 with +07:00
  section: Section;
}

// ==========================================
// 7. Timetable (UC007, UC008)
// ==========================================

export interface TimetableItem {
  sectionId: number;
  sectionCode: string;
  subjectCode: string;
  subjectName: string;
  dayOfWeek: number;
  date: string; // YYYY-MM-DD
  startPeriod: number;
  endPeriod: number;
  roomCode: string;
  lecturerName: string;
  startWeek: number;
  endWeek: number;
  weekType: WeekType;
}

export interface Timetable {
  week: number;
  currentWeek: number | null;
  numWeeks: number;
  weekStartDate: string; // YYYY-MM-DD
  weekEndDate: string; // YYYY-MM-DD
  items: TimetableItem[];
}

export interface ScheduleConflict {
  type: "STUDENT" | "LECTURER" | "ROOM";
  sectionA: string;
  sectionB: string;
  dayOfWeek: number;
  periods: ConflictRange;
  weeks: ConflictRange;
  field?: string;
  studentCode?: string;
  message?: string;
}

export type Conflict = ScheduleConflict;

export interface ScheduleSlot {
  sectionCode?: string | null;
  dayOfWeek: number;
  startPeriod: number;
  endPeriod: number;
  startWeek?: number;
  endWeek?: number;
  weekType?: WeekType;
  roomId?: number | null;
  lecturerId?: number | null;
}

// ==========================================
// 8. Attendance and Gradebook (UC010)
// ==========================================

export type AttendanceStatus = "PRESENT" | "ABSENT" | "LATE" | "EXCUSED";

export interface AttendanceEntry {
  studentId: number;
  studentCode: string;
  fullName: string;
  email: string | null;
  status: AttendanceStatus | null;
}

export interface AttendanceSheet {
  sectionId: number;
  sectionCode: string;
  classDate: string;
  scheduledDates: string[];
  items: AttendanceEntry[];
}

export interface AttendanceUpdateItem {
  studentId: number;
  status: AttendanceStatus;
}

export interface AttendanceUpdateRequest {
  classDate: string;
  items: AttendanceUpdateItem[];
}

export interface GradeComponent {
  id: number;
  name: string;
  weightPercentage: number;
  maxScore: number;
  sortOrder: number;
}

export interface GradeComponentInput {
  name: string;
  weightPercentage: number;
  maxScore: number;
}

export interface GradeComponentsRequest {
  items: GradeComponentInput[];
}

export interface StudentGradeRow {
  studentId: number;
  studentCode: string;
  fullName: string;
  email: string | null;
  scores: Record<number, number | null>;
  finalScore: number | null;
}

export interface GradeBook {
  sectionId: number;
  sectionCode: string;
  components: GradeComponent[];
  items: StudentGradeRow[];
}

export interface GradeUpdateItem {
  studentId: number;
  scores: Record<number, number | null>;
}

export interface GradeUpdateRequest {
  items: GradeUpdateItem[];
}

// ==========================================
// 9. Tuition and Electronic Receipts
// ==========================================

export type InvoiceStatus = "UNPAID" | "PAID" | "CANCELLED";

export interface TuitionRate {
  id: number;
  cohort: string | null;
  major: string | null;
  effectiveFrom: string;
  effectiveTo: string | null;
  pricePerCredit: number;
  description: string | null;
  createdAt: string;
}

export interface TuitionRateOptions {
  majors: string[];
}

export interface TuitionRateCreateRequest {
  cohort?: string | null;
  major?: string | null;
  effectiveFrom?: string | null;
  effectiveTo?: string | null;
  pricePerCredit: number;
  description?: string | null;
}

export type TuitionRateUpdateRequest = TuitionRateCreateRequest;

export interface TuitionInvoiceItem {
  id: number;
  subjectId: number;
  subjectCode: string;
  subjectName: string;
  credits: number;
  tuitionCredits: number;
  pricePerCredit: number;
  amount: number;
}

export interface Receipt {
  id: number;
  receiptNo: string;
  invoiceId: number;
  studentId: number;
  studentCode: string | null;
  studentName: string | null;
  amount: number;
  amountInWords: string | null;
  paymentMethod: string;
  issuedAt: string;
  receiptData: Record<string, unknown>;
}

export interface TuitionInvoice {
  id: number;
  studentId: number;
  studentCode?: string | null;
  studentName?: string | null;
  cohort?: string | null;
  major?: string | null;
  totalTuition: number;
  amountDue: number;
  amountPaid: number;
  balance: number;
  status: InvoiceStatus;
  isStale: boolean;
  items?: TuitionInvoiceItem[];
  receipts?: Receipt[];
  createdAt: string;
  updatedAt: string;
}

export interface PaymentCreateRequest {
  idempotencyKey: string;
}

export interface InvoiceGenerateRequest {
  studentId?: number | null;
}

export interface InvoiceGenerateResult {
  totalGenerated: number;
  totalSkipped: number;
  message: string;
}

export interface TuitionSummary {
  totalInvoices: number;
  totalAmountDue: number;
  totalAmountPaid: number;
  totalBalance: number;
  paidCount: number;
  unpaidCount: number;
}
