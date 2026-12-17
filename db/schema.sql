-- =====================================================================
-- QLDT - Hệ thống Quản lý và Đăng ký Lớp
-- Lược đồ quan hệ chuẩn hóa (14 bảng - vận hành mặc định học kỳ 2026.2)
--
-- Hệ quản trị: MySQL 8.0.16+ / MySQL 8.4 (hỗ trợ CHECK tham chiếu liên cột)
-- Múi giờ chuẩn: Asia/Ho_Chi_Minh (+07:00)
-- Quy ước đặt tên:
--   - Tên bảng & cột: UPPER_SNAKE_CASE (bảng), snake_case (cột)
--   - Khóa chính: <tên_đơn>_id (BIGINT AUTO_INCREMENT)
--   - Toàn bộ khóa ngoại: ON UPDATE CASCADE ON DELETE RESTRICT
--     (việc xóa cascade lớp học phần do tầng Service điều phối nguyên tử)
-- =====================================================================

CREATE DATABASE IF NOT EXISTS qldt
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE qldt;

SET NAMES utf8mb4;
SET time_zone = '+07:00';
SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- Dọn dẹp toàn bộ bảng (bao gồm cả các bảng cũ đã loại bỏ nếu còn tồn tại)
-- ---------------------------------------------------------------------
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS RECEIPTS;
DROP TABLE IF EXISTS RECEIPT_SEQUENCES;
DROP TABLE IF EXISTS TUITION_PAYMENTS;
DROP TABLE IF EXISTS TUITION_INSTALLMENTS;
DROP TABLE IF EXISTS TUITION_INVOICE_ITEMS;
DROP TABLE IF EXISTS TUITION_INVOICES;
DROP TABLE IF EXISTS TUITION_RATES;
DROP TABLE IF EXISTS STUDENT_GRADES;
DROP TABLE IF EXISTS SECTION_GRADE_COMPONENTS;
DROP TABLE IF EXISTS ATTENDANCE_RECORDS;
DROP TABLE IF EXISTS REGISTRATIONS;
DROP TABLE IF EXISTS COURSE_SECTIONS;
DROP TABLE IF EXISTS SEMESTERS;
DROP TABLE IF EXISTS LECTURERS;
DROP TABLE IF EXISTS STUDENTS;
DROP TABLE IF EXISTS USERS;
DROP TABLE IF EXISTS SUBJECTS;
DROP TABLE IF EXISTS ROOMS;
SET FOREIGN_KEY_CHECKS = 1;

-- =====================================================================
-- 1. BẢNG USERS — Tài khoản đăng nhập của toàn bộ người dùng
-- Thuộc tính & Giới hạn:
--   - user_id       : BIGINT, PK, tự tăng (> 0) — Khóa định danh tài khoản.
--   - username      : VARCHAR(50), NOT NULL, UNIQUE — Tên đăng nhập duy nhất.
--   - password_hash : VARCHAR(100), NOT NULL — Chuỗi băm mật khẩu chuẩn Bcrypt.
--   - full_name     : VARCHAR(100), NOT NULL — Họ và tên hiển thị.
--   - email         : VARCHAR(100), NULL, UNIQUE — Địa chỉ email liên hệ (nếu có).
--   - role          : ENUM('ADMIN','LECTURER','STUDENT'), NOT NULL — Vai trò phân quyền.
--   - status        : ENUM('ACTIVE','LOCKED'), NOT NULL, DEFAULT 'ACTIVE' — Trạng thái khóa/mở.
-- =====================================================================
CREATE TABLE USERS (
    user_id       BIGINT                               NOT NULL AUTO_INCREMENT COMMENT 'Mã tài khoản',
    username      VARCHAR(50)                          NOT NULL                COMMENT 'Tên đăng nhập',
    password_hash VARCHAR(100)                         NOT NULL                COMMENT 'Mật khẩu đã băm (Bcrypt)',
    full_name     VARCHAR(100)                         NOT NULL                COMMENT 'Họ và tên',
    email         VARCHAR(100)                             NULL                COMMENT 'Email liên hệ',
    role          ENUM('ADMIN', 'LECTURER', 'STUDENT') NOT NULL                COMMENT 'Vai trò hệ thống',
    status        ENUM('ACTIVE', 'LOCKED')             NOT NULL DEFAULT 'ACTIVE' COMMENT 'Trạng thái tài khoản',
    PRIMARY KEY (user_id),
    UNIQUE KEY uk_users_username (username),
    UNIQUE KEY uk_users_email (email)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Tài khoản đăng nhập của mọi vai trò';

-- =====================================================================
-- 2. BẢNG STUDENTS — Hồ sơ sinh viên (liên kết 1-1 với USERS)
-- Thuộc tính & Giới hạn:
--   - student_id   : BIGINT, PK, tự tăng — Mã sinh viên nội bộ (khóa kỹ thuật).
--   - user_id      : BIGINT, NOT NULL, UNIQUE, FK -> USERS(user_id) — Tài khoản đăng nhập.
--   - student_code : VARCHAR(20), NOT NULL, UNIQUE — Mã số sinh viên (MSSV, vd: 20210001).
--   - cohort       : VARCHAR(10), NULL — Khóa tuyển sinh (vd: K66), dùng đối chiếu đơn giá học phí.
--   - major        : VARCHAR(100), NULL — Chuyên ngành đào tạo, dùng đối chiếu đơn giá học phí.
-- =====================================================================
CREATE TABLE STUDENTS (
    student_id   BIGINT       NOT NULL AUTO_INCREMENT COMMENT 'Mã sinh viên (khóa kỹ thuật)',
    user_id      BIGINT       NOT NULL                COMMENT 'Tài khoản tương ứng',
    student_code VARCHAR(20)  NOT NULL                COMMENT 'Mã số sinh viên (MSSV)',
    cohort       VARCHAR(10)      NULL                COMMENT 'Khóa học (vd: K66)',
    major        VARCHAR(100)     NULL                COMMENT 'Ngành đào tạo',
    PRIMARY KEY (student_id),
    UNIQUE KEY uk_students_user_id (user_id),
    UNIQUE KEY uk_students_code (student_code),
    CONSTRAINT fk_students_user FOREIGN KEY (user_id) REFERENCES USERS (user_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Hồ sơ sinh viên';

-- =====================================================================
-- 3. BẢNG LECTURERS — Hồ sơ giảng viên (liên kết 1-1 với USERS)
-- Thuộc tính & Giới hạn:
--   - lecturer_id   : BIGINT, PK, tự tăng — Mã giảng viên nội bộ (khóa kỹ thuật).
--   - user_id       : BIGINT, NOT NULL, UNIQUE, FK -> USERS(user_id) — Tài khoản đăng nhập.
--   - lecturer_code : VARCHAR(20), NOT NULL, UNIQUE — Mã cán bộ giảng viên (vd: GV001).
--   - department    : VARCHAR(100), NULL — Trường / Viện / Khoa / Bộ môn trực thuộc.
-- =====================================================================
CREATE TABLE LECTURERS (
    lecturer_id   BIGINT       NOT NULL AUTO_INCREMENT COMMENT 'Mã giảng viên (khóa kỹ thuật)',
    user_id       BIGINT       NOT NULL                COMMENT 'Tài khoản tương ứng',
    lecturer_code VARCHAR(20)  NOT NULL                COMMENT 'Mã giảng viên',
    department    VARCHAR(100)     NULL                COMMENT 'Bộ môn / khoa trực thuộc',
    PRIMARY KEY (lecturer_id),
    UNIQUE KEY uk_lecturers_user_id (user_id),
    UNIQUE KEY uk_lecturers_code (lecturer_code),
    CONSTRAINT fk_lecturers_user FOREIGN KEY (user_id) REFERENCES USERS (user_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Hồ sơ giảng viên';

-- =====================================================================
-- 4. BẢNG SUBJECTS — Danh mục môn học / học phần
-- Thuộc tính & Giới hạn:
--   - subject_id      : BIGINT, PK, tự tăng — Khóa kỹ thuật môn học.
--   - subject_code    : VARCHAR(20), NOT NULL, UNIQUE — Mã học phần (vd: IT3180).
--   - name            : VARCHAR(150), NOT NULL — Tên học phần.
--   - credits         : INT, NOT NULL, CHECK (> 0) — Số tín chỉ học tập (tính trần/sàn 12-24 TC).
--   - tuition_credits : DECIMAL(4,1), NULL, CHECK (> 0 nếu khác NULL) — Tín chỉ học phí (TCHP; NULL sẽ lấy bằng credits).
--   - description     : TEXT, NULL — Đơn vị phụ trách và mô tả tóm tắt học phần.
-- =====================================================================
CREATE TABLE SUBJECTS (
    subject_id      BIGINT        NOT NULL AUTO_INCREMENT COMMENT 'Mã môn học (khóa kỹ thuật)',
    subject_code    VARCHAR(20)   NOT NULL                COMMENT 'Mã học phần',
    name            VARCHAR(150)  NOT NULL                COMMENT 'Tên môn học',
    credits         INT           NOT NULL                COMMENT 'Số tín chỉ học tập',
    tuition_credits DECIMAL(4, 1)     NULL                COMMENT 'Số tín chỉ học phí (TCHP)',
    description     TEXT              NULL                COMMENT 'Đơn vị & mô tả môn học',
    PRIMARY KEY (subject_id),
    UNIQUE KEY uk_subjects_code (subject_code),
    CONSTRAINT ck_subjects_credits CHECK (credits > 0),
    CONSTRAINT ck_subjects_tuition_credits CHECK (tuition_credits IS NULL OR tuition_credits > 0)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Danh mục môn học';

-- =====================================================================
-- 5. BẢNG ROOMS — Danh mục phòng học vật lý (10 phòng tiêu chuẩn D9, B1, D4)
-- Thuộc tính & Giới hạn:
--   - room_id   : BIGINT, PK, tự tăng — Khóa kỹ thuật phòng học.
--   - room_code : VARCHAR(20), NOT NULL, UNIQUE — Mã phòng (vd: D9-101, B1-201, D4-101).
--   - building  : VARCHAR(50), NULL — Tên tòa nhà / giảng đường (D9, B1, D4).
--   - capacity  : INT, NOT NULL, CHECK (> 0) — Sức chứa tối đa của phòng (chặn trần max_capacity của lớp).
-- =====================================================================
CREATE TABLE ROOMS (
    room_id   BIGINT      NOT NULL AUTO_INCREMENT COMMENT 'Mã phòng (khóa kỹ thuật)',
    room_code VARCHAR(20) NOT NULL                COMMENT 'Mã phòng học (vd: D9-101)',
    building  VARCHAR(50)     NULL                COMMENT 'Tòa nhà (D9, B1, D4)',
    capacity  INT         NOT NULL                COMMENT 'Sức chứa tối đa (chỗ ngồi)',
    PRIMARY KEY (room_id),
    UNIQUE KEY uk_rooms_code (room_code),
    CONSTRAINT ck_rooms_capacity CHECK (capacity > 0)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Danh mục phòng học';

-- =====================================================================
-- 6. BẢNG COURSE_SECTIONS — Lớp học phần mở trong học kỳ mặc định 2026.2 (20 tuần)
-- Thuộc tính & Giới hạn:
--   - section_id         : BIGINT, PK, tự tăng — Khóa kỹ thuật lớp học phần.
--   - section_code       : VARCHAR(20), NOT NULL, UNIQUE — Mã lớp học phần (vd: 150001).
--   - subject_id         : BIGINT, NOT NULL, FK -> SUBJECTS(subject_id) — Học phần tương ứng.
--   - lecturer_id        : BIGINT, NOT NULL, FK -> LECTURERS(lecturer_id) — Giảng viên phụ trách.
--   - room_id            : BIGINT, NOT NULL, FK -> ROOMS(room_id) — Phòng học được xếp.
--   - day_of_week        : TINYINT, NOT NULL, CHECK (2..7) — Thứ học trong tuần (2 = Thứ Hai .. 7 = Thứ Bảy; 6 ngày/tuần).
--   - start_period       : TINYINT, NOT NULL, CHECK (1..10) — Tiết bắt đầu trong ngày (tối đa 10 tiết/ngày).
--   - end_period         : TINYINT, NOT NULL, CHECK (start_period..10) — Tiết kết thúc (>= start_period và <= 10).
--   - start_week         : TINYINT, NOT NULL, CHECK (1..20) — Tuần bắt đầu học trong kỳ 2026.2.
--   - end_week           : TINYINT, NOT NULL, CHECK (start_week..20) — Tuần kết thúc học (>= start_week và <= 20).
--   - week_type          : ENUM('ALL','ODD','EVEN'), NOT NULL, DEFAULT 'ALL' — Kiểu tuần học (ALL: hàng tuần, ODD: tuần lẻ, EVEN: tuần chẵn).
--   - max_capacity       : INT, NOT NULL, CHECK (> 0) — Sĩ số tối đa của lớp (Service kiểm tra <= ROOMS.capacity).
--   - current_enrollment : INT, NOT NULL, DEFAULT 0, CHECK (0..max_capacity) — Sĩ số đã đăng ký hiện tại (chống vượt sĩ số ở tầng DB).
-- =====================================================================
CREATE TABLE COURSE_SECTIONS (
    section_id         BIGINT                       NOT NULL AUTO_INCREMENT COMMENT 'Mã lớp học phần (khóa kỹ thuật)',
    section_code       VARCHAR(20)                  NOT NULL                COMMENT 'Mã lớp học phần',
    subject_id         BIGINT                       NOT NULL                COMMENT 'Môn học',
    lecturer_id        BIGINT                       NOT NULL                COMMENT 'Giảng viên phụ trách',
    room_id            BIGINT                       NOT NULL                COMMENT 'Phòng học',
    day_of_week        TINYINT                      NOT NULL                COMMENT 'Thứ học (2 = Thứ Hai .. 7 = Thứ Bảy)',
    start_period       TINYINT                      NOT NULL                COMMENT 'Tiết bắt đầu (1..10)',
    end_period         TINYINT                      NOT NULL                COMMENT 'Tiết kết thúc (1..10)',
    start_week         TINYINT                      NOT NULL                COMMENT 'Tuần bắt đầu (1..20)',
    end_week           TINYINT                      NOT NULL                COMMENT 'Tuần kết thúc (1..20)',
    week_type          ENUM('ALL', 'ODD', 'EVEN')   NOT NULL DEFAULT 'ALL'  COMMENT 'Kiểu tuần: ALL (hàng tuần), ODD (tuần lẻ), EVEN (tuần chẵn)',
    max_capacity       INT                          NOT NULL                COMMENT 'Sĩ số tối đa',
    current_enrollment INT                          NOT NULL DEFAULT 0      COMMENT 'Sĩ số hiện tại',
    PRIMARY KEY (section_id),
    UNIQUE KEY uk_course_sections_code (section_code),
    KEY ix_course_sections_subject (subject_id),
    KEY ix_course_sections_lecturer (lecturer_id),
    KEY ix_course_sections_room_day (room_id, day_of_week),
    CONSTRAINT fk_course_sections_subject FOREIGN KEY (subject_id) REFERENCES SUBJECTS (subject_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_course_sections_lecturer FOREIGN KEY (lecturer_id) REFERENCES LECTURERS (lecturer_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_course_sections_room FOREIGN KEY (room_id) REFERENCES ROOMS (room_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_course_sections_day CHECK (day_of_week BETWEEN 2 AND 7),
    CONSTRAINT ck_course_sections_start_period CHECK (start_period BETWEEN 1 AND 10),
    CONSTRAINT ck_course_sections_end_period CHECK (end_period >= start_period AND end_period <= 10),
    CONSTRAINT ck_course_sections_start_week CHECK (start_week >= 1 AND start_week <= 20),
    CONSTRAINT ck_course_sections_end_week CHECK (end_week >= start_week AND end_week <= 20),
    CONSTRAINT ck_course_sections_max_capacity CHECK (max_capacity > 0),
    CONSTRAINT ck_course_sections_enrollment CHECK (current_enrollment >= 0 AND current_enrollment <= max_capacity)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Lớp học phần mở trong học kỳ 2026.2';

-- =====================================================================
-- 7. BẢNG REGISTRATIONS — Bản ghi đăng ký lớp của sinh viên
-- Thuộc tính & Giới hạn:
--   - registration_id : BIGINT, PK, tự tăng — Mã lượt đăng ký.
--   - student_id      : BIGINT, NOT NULL, FK -> STUDENTS(student_id) — Sinh viên đăng ký.
--   - section_id      : BIGINT, NOT NULL, FK -> COURSE_SECTIONS(section_id) — Lớp học phần được đăng ký.
--   - registered_at   : DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP — Thời điểm đăng ký (giờ VN +07:00).
--   - Ràng buộc duy nhất: (student_id, section_id) — Một sinh viên không thể đăng ký trùng cùng một lớp.
-- =====================================================================
CREATE TABLE REGISTRATIONS (
    registration_id BIGINT   NOT NULL AUTO_INCREMENT            COMMENT 'Mã đăng ký',
    student_id      BIGINT   NOT NULL                           COMMENT 'Sinh viên',
    section_id      BIGINT   NOT NULL                           COMMENT 'Lớp học phần',
    registered_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Thời điểm đăng ký (+07:00)',
    PRIMARY KEY (registration_id),
    UNIQUE KEY uk_registrations_student_section (student_id, section_id),
    KEY ix_registrations_section (section_id),
    KEY ix_registrations_student (student_id),
    CONSTRAINT fk_registrations_student FOREIGN KEY (student_id) REFERENCES STUDENTS (student_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_registrations_section FOREIGN KEY (section_id) REFERENCES COURSE_SECTIONS (section_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Bản ghi đăng ký lớp học phần của sinh viên';

-- =====================================================================
-- 8. BẢNG ATTENDANCE_RECORDS — Điểm danh sinh viên theo từng buổi học
-- Thuộc tính & Giới hạn:
--   - attendance_id     : BIGINT, PK, tự tăng — Mã bản ghi điểm danh.
--   - section_id        : BIGINT, NOT NULL, FK -> COURSE_SECTIONS(section_id) — Lớp học phần.
--   - student_id        : BIGINT, NOT NULL, FK -> STUDENTS(student_id) — Sinh viên được điểm danh.
--   - class_date        : DATE, NOT NULL — Ngày học thực tế (phải khớp lịch học của lớp).
--   - status            : ENUM('PRESENT','ABSENT','LATE','EXCUSED'), NOT NULL — Trạng thái có mặt/vắng/muộn/có phép.
--   - marked_by_user_id : BIGINT, NOT NULL, FK -> USERS(user_id) — Tài khoản giảng viên thực hiện điểm danh.
--   - updated_at        : DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP — Thời điểm lưu/cập nhật cuối.
--   - Ràng buộc duy nhất: (section_id, student_id, class_date) — Mỗi SV chỉ có 1 trạng thái/lớp/ngày học.
-- =====================================================================
CREATE TABLE ATTENDANCE_RECORDS (
    attendance_id     BIGINT                                      NOT NULL AUTO_INCREMENT COMMENT 'Mã điểm danh',
    section_id        BIGINT                                      NOT NULL                COMMENT 'Lớp học phần',
    student_id        BIGINT                                      NOT NULL                COMMENT 'Sinh viên',
    class_date        DATE                                        NOT NULL                COMMENT 'Ngày học theo lịch',
    status            ENUM('PRESENT', 'ABSENT', 'LATE', 'EXCUSED') NOT NULL               COMMENT 'Trạng thái điểm danh',
    marked_by_user_id BIGINT                                      NOT NULL                COMMENT 'Người điểm danh',
    updated_at        DATETIME                                    NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Thời điểm cập nhật',
    PRIMARY KEY (attendance_id),
    UNIQUE KEY uq_attendance_section_student_date (section_id, student_id, class_date),
    KEY ix_attendance_section_date (section_id, class_date),
    CONSTRAINT fk_attendance_section FOREIGN KEY (section_id) REFERENCES COURSE_SECTIONS (section_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_attendance_student FOREIGN KEY (student_id) REFERENCES STUDENTS (student_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_attendance_marked_by FOREIGN KEY (marked_by_user_id) REFERENCES USERS (user_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Điểm danh theo buổi học của lớp học phần';

-- =====================================================================
-- 9. BẢNG SECTION_GRADE_COMPONENTS — Cấu hình cột điểm thành phần của lớp
-- Thuộc tính & Giới hạn:
--   - component_id      : BIGINT, PK, tự tăng — Mã cột điểm.
--   - section_id        : BIGINT, NOT NULL, FK -> COURSE_SECTIONS(section_id) — Lớp học phần (tối đa 1-10 cột/lớp).
--   - name              : VARCHAR(80), NOT NULL — Tên cột điểm (vd: Chuyên cần, Giữa kỳ, Cuối kỳ).
--   - weight_percentage : DECIMAL(5,2), NOT NULL, CHECK (> 0 AND <= 100) — Trọng số % (tổng toàn lớp = 100%).
--   - max_score         : DECIMAL(5,2), NOT NULL, CHECK (> 0 AND <= 100) — Thang điểm tối đa của cột (thường là 10).
--   - sort_order        : INT, NOT NULL — Thứ tự hiển thị cột điểm trong bảng điểm.
--   - Ràng buộc duy nhất: (section_id, name) và (section_id, sort_order).
-- =====================================================================
CREATE TABLE SECTION_GRADE_COMPONENTS (
    component_id      BIGINT       NOT NULL AUTO_INCREMENT COMMENT 'Mã cột điểm',
    section_id        BIGINT       NOT NULL                COMMENT 'Lớp học phần',
    name              VARCHAR(80)  NOT NULL                COMMENT 'Tên cột điểm',
    weight_percentage DECIMAL(5,2) NOT NULL                COMMENT 'Trọng số (%)',
    max_score         DECIMAL(5,2) NOT NULL                COMMENT 'Điểm tối đa của cột',
    sort_order        INT          NOT NULL                COMMENT 'Thứ tự cột',
    PRIMARY KEY (component_id),
    UNIQUE KEY uq_grade_components_section_name (section_id, name),
    UNIQUE KEY uq_grade_components_section_order (section_id, sort_order),
    KEY ix_grade_components_section (section_id),
    CONSTRAINT fk_grade_components_section FOREIGN KEY (section_id) REFERENCES COURSE_SECTIONS (section_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_grade_components_weight_range CHECK (weight_percentage > 0 AND weight_percentage <= 100),
    CONSTRAINT ck_grade_components_max_score_positive CHECK (max_score > 0 AND max_score <= 100)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Cấu hình cột điểm thành phần của lớp học phần';

-- =====================================================================
-- 10. BẢNG STUDENT_GRADES — Điểm thành phần của từng sinh viên
-- Thuộc tính & Giới hạn:
--   - grade_id           : BIGINT, PK, tự tăng — Mã bản ghi điểm.
--   - component_id       : BIGINT, NOT NULL, FK -> SECTION_GRADE_COMPONENTS(component_id) — Cột điểm thành phần.
--   - student_id         : BIGINT, NOT NULL, FK -> STUDENTS(student_id) — Sinh viên nhận điểm.
--   - score              : DECIMAL(5,2), NOT NULL, CHECK (>= 0) — Điểm đạt được (Service kiểm tra <= max_score).
--   - updated_at         : DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP — Thời điểm nhập/sửa điểm.
--   - updated_by_user_id : BIGINT, NOT NULL, FK -> USERS(user_id) — Tài khoản giảng viên nhập điểm.
--   - Ràng buộc duy nhất : (component_id, student_id) — Mỗi SV có tối đa 1 điểm trên mỗi cột điểm.
-- =====================================================================
CREATE TABLE STUDENT_GRADES (
    grade_id           BIGINT       NOT NULL AUTO_INCREMENT            COMMENT 'Mã bản ghi điểm',
    component_id       BIGINT       NOT NULL                           COMMENT 'Cột điểm thành phần',
    student_id         BIGINT       NOT NULL                           COMMENT 'Sinh viên',
    score              DECIMAL(5,2) NOT NULL                           COMMENT 'Điểm số (>= 0)',
    updated_at         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Thời điểm cập nhật',
    updated_by_user_id BIGINT       NOT NULL                           COMMENT 'Giảng viên nhập điểm',
    PRIMARY KEY (grade_id),
    UNIQUE KEY uq_student_grades_component_student (component_id, student_id),
    KEY ix_student_grades_student (student_id),
    CONSTRAINT fk_student_grades_component FOREIGN KEY (component_id) REFERENCES SECTION_GRADE_COMPONENTS (component_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_student_grades_student FOREIGN KEY (student_id) REFERENCES STUDENTS (student_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_student_grades_updated_by FOREIGN KEY (updated_by_user_id) REFERENCES USERS (user_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_student_grades_score_nonnegative CHECK (score >= 0)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Điểm thành phần của sinh viên';

-- =====================================================================
-- 11. BẢNG TUITION_RATES — Bảng đơn giá 1 tín chỉ học phí (TCHP) kỳ 2026.2
-- Thuộc tính & Giới hạn:
--   - rate_id          : BIGINT, PK, tự tăng — Mã cấu hình đơn giá.
--   - cohort           : VARCHAR(10), NULL — Khóa áp dụng (NULL = áp dụng mọi khóa).
--   - major            : VARCHAR(100), NULL — Ngành áp dụng (NULL = áp dụng mọi ngành).
--   - effective_from   : DATE, NOT NULL — Ngày bắt đầu có hiệu lực.
--   - effective_to     : DATE, NULL, CHECK (NULL hoặc >= effective_from) — Ngày hết hiệu lực (NULL = không giới hạn).
--   - price_per_credit : BIGINT, NOT NULL, CHECK (> 0) — Đơn giá 1 TCHP tính bằng đồng (VND).
--   - description      : VARCHAR(255), NULL — Ghi chú / diễn giải quy định đơn giá.
--   - created_at       : DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP — Thời điểm tạo đơn giá.
-- =====================================================================
CREATE TABLE TUITION_RATES (
    rate_id          BIGINT       NOT NULL AUTO_INCREMENT            COMMENT 'Mã đơn giá',
    cohort           VARCHAR(10)      NULL                           COMMENT 'Khóa sinh viên (NULL = áp dụng chung)',
    major            VARCHAR(100)     NULL                           COMMENT 'Ngành học (NULL = áp dụng chung)',
    effective_from   DATE         NOT NULL                           COMMENT 'Ngày bắt đầu hiệu lực',
    effective_to     DATE             NULL                           COMMENT 'Ngày kết thúc hiệu lực (NULL = không giới hạn)',
    price_per_credit BIGINT       NOT NULL                           COMMENT 'Đơn giá 1 TCHP (VND)',
    description      VARCHAR(255)     NULL                           COMMENT 'Mô tả / ghi chú',
    created_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Thời điểm tạo',
    PRIMARY KEY (rate_id),
    KEY ix_tuition_rates_effective_lookup (cohort, major, effective_from, effective_to),
    CONSTRAINT ck_tuition_rates_price CHECK (price_per_credit > 0),
    CONSTRAINT ck_tuition_rates_effective_range CHECK (effective_to IS NULL OR effective_to >= effective_from)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Đơn giá học phí theo tín chỉ học phí kỳ 2026.2';

-- =====================================================================
-- 12. BẢNG TUITION_INVOICES — Hóa đơn học phí kỳ 2026.2 (1 hóa đơn / sinh viên)
-- Thuộc tính & Giới hạn:
--   - invoice_id    : BIGINT, PK, tự tăng — Mã hóa đơn học phí.
--   - student_id    : BIGINT, NOT NULL, UNIQUE, FK -> STUDENTS(student_id) — Mỗi SV có tối đa 1 hóa đơn trong kỳ 2026.2.
--   - total_tuition : BIGINT, NOT NULL, DEFAULT 0, CHECK (>= 0) — Tổng tiền học phí của các môn đã đăng ký (VND).
--   - amount_due    : BIGINT, NOT NULL, DEFAULT 0, CHECK (>= 0) — Tổng số tiền phải nộp (VND, bằng total_tuition).
--   - amount_paid   : BIGINT, NOT NULL, DEFAULT 0, CHECK (>= 0) — Số tiền đã nộp (0 hoặc bằng amount_due do nộp 1 lần).
--   - status        : ENUM('UNPAID','PAID','CANCELLED'), NOT NULL, DEFAULT 'UNPAID' — Trạng thái thanh toán hóa đơn.
--   - is_stale      : BOOLEAN, NOT NULL, DEFAULT FALSE — Cờ báo danh sách lớp/đơn giá thay đổi sau khi đã nộp tiền.
--   - created_at    : DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP — Thời điểm khởi tạo hóa đơn.
--   - updated_at    : DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP — Lần cập nhật gần nhất.
-- =====================================================================
CREATE TABLE TUITION_INVOICES (
    invoice_id    BIGINT                              NOT NULL AUTO_INCREMENT COMMENT 'Mã hóa đơn',
    student_id    BIGINT                              NOT NULL                COMMENT 'Sinh viên (1 hóa đơn/SV)',
    total_tuition BIGINT                              NOT NULL DEFAULT 0      COMMENT 'Tổng học phí môn học (VND)',
    amount_due    BIGINT                              NOT NULL DEFAULT 0      COMMENT 'Số tiền phải nộp (VND)',
    amount_paid   BIGINT                              NOT NULL DEFAULT 0      COMMENT 'Số tiền đã nộp (VND)',
    status        ENUM('UNPAID', 'PAID', 'CANCELLED') NOT NULL DEFAULT 'UNPAID' COMMENT 'Trạng thái hóa đơn',
    is_stale      BOOLEAN                             NOT NULL DEFAULT FALSE  COMMENT 'Đánh dấu biến động môn sau khi nộp',
    created_at    DATETIME                            NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Thời điểm tạo',
    updated_at    DATETIME                            NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Cập nhật cuối',
    PRIMARY KEY (invoice_id),
    UNIQUE KEY uq_tuition_invoices_student (student_id),
    CONSTRAINT fk_tuition_invoices_student FOREIGN KEY (student_id) REFERENCES STUDENTS (student_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_tuition_invoices_total CHECK (total_tuition >= 0),
    CONSTRAINT ck_tuition_invoices_due CHECK (amount_due >= 0),
    CONSTRAINT ck_tuition_invoices_paid CHECK (amount_paid >= 0)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Hóa đơn học phí của sinh viên kỳ 2026.2';

-- =====================================================================
-- 13. BẢNG TUITION_INVOICE_ITEMS — Chi tiết snapshot từng môn học trong hóa đơn
-- Thuộc tính & Giới hạn:
--   - item_id          : BIGINT, PK, tự tăng — Mã dòng chi tiết hóa đơn.
--   - invoice_id       : BIGINT, NOT NULL, FK -> TUITION_INVOICES(invoice_id) — Hóa đơn cha.
--   - subject_id       : BIGINT, NOT NULL, FK -> SUBJECTS(subject_id) — Môn học phát sinh học phí.
--   - subject_code     : VARCHAR(20), NOT NULL — Mã môn học lưu snapshot tại thời điểm lập hóa đơn.
--   - subject_name     : VARCHAR(150), NOT NULL — Tên môn học lưu snapshot.
--   - credits          : INT, NOT NULL, CHECK (> 0) — Số tín chỉ học tập lưu snapshot.
--   - tuition_credits  : DECIMAL(4,1), NOT NULL, CHECK (> 0) — Số TCHP áp dụng tính tiền lưu snapshot.
--   - price_per_credit : BIGINT, NOT NULL, CHECK (> 0) — Đơn giá 1 TCHP (VND) lưu snapshot.
--   - amount           : BIGINT, NOT NULL, CHECK (>= 0) — Thành tiền môn học = floor(tuition_credits * price_per_credit).
-- =====================================================================
CREATE TABLE TUITION_INVOICE_ITEMS (
    item_id          BIGINT        NOT NULL AUTO_INCREMENT COMMENT 'Mã dòng hóa đơn',
    invoice_id       BIGINT        NOT NULL                COMMENT 'Hóa đơn cha',
    subject_id       BIGINT        NOT NULL                COMMENT 'Môn học',
    subject_code     VARCHAR(20)   NOT NULL                COMMENT 'Mã môn học (snapshot)',
    subject_name     VARCHAR(150)  NOT NULL                COMMENT 'Tên môn học (snapshot)',
    credits          INT           NOT NULL                COMMENT 'Số TC (snapshot)',
    tuition_credits  DECIMAL(4, 1) NOT NULL                COMMENT 'Số TCHP (snapshot)',
    price_per_credit BIGINT        NOT NULL                COMMENT 'Đơn giá 1 TCHP (snapshot)',
    amount           BIGINT        NOT NULL                COMMENT 'Thành tiền môn học (VND)',
    PRIMARY KEY (item_id),
    KEY ix_tuition_invoice_items_invoice (invoice_id),
    CONSTRAINT fk_invoice_items_invoice FOREIGN KEY (invoice_id) REFERENCES TUITION_INVOICES (invoice_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_invoice_items_subject FOREIGN KEY (subject_id) REFERENCES SUBJECTS (subject_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_invoice_items_credits CHECK (credits > 0),
    CONSTRAINT ck_invoice_items_tuition_credits CHECK (tuition_credits > 0),
    CONSTRAINT ck_invoice_items_price CHECK (price_per_credit > 0),
    CONSTRAINT ck_invoice_items_amount CHECK (amount >= 0)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Chi tiết từng môn học trong hóa đơn học phí';

-- =====================================================================
-- 14. BẢNG RECEIPTS — Giao dịch thanh toán một lần & Biên lai điện tử bất biến
-- (Đã hợp nhất TUITION_PAYMENTS vào RECEIPTS và bỏ bảng đếm RECEIPT_SEQUENCES)
-- Thuộc tính & Giới hạn:
--   - receipt_id      : BIGINT, PK, tự tăng — Mã giao dịch & biên lai (dùng sinh số biên lai BL-2026.2-xxxxxx).
--   - receipt_no      : VARCHAR(50), NOT NULL, UNIQUE — Số biên lai định dạng BL-2026.2-<6 chữ số>.
--   - invoice_id      : BIGINT, NOT NULL, FK -> TUITION_INVOICES(invoice_id) — Hóa đơn được thanh toán.
--   - student_id      : BIGINT, NOT NULL, FK -> STUDENTS(student_id) — Sinh viên nộp tiền & nhận biên lai.
--   - amount          : BIGINT, NOT NULL, CHECK (> 0) — Số tiền thanh toán một lần toàn bộ dư nợ (VND).
--   - idempotency_key : VARCHAR(64), NOT NULL — Khóa chống thanh toán trùng lặp do client gửi.
--   - payment_method  : VARCHAR(50), NOT NULL, DEFAULT 'SIMULATED' — Phương thức thanh toán trực tuyến.
--   - issued_at       : DATETIME, NOT NULL, DEFAULT CURRENT_TIMESTAMP — Thời điểm thanh toán & cấp biên lai (+07:00).
--   - receipt_data    : JSON, NOT NULL — Dữ liệu snapshot bất biến dùng để kết xuất file PDF biên lai.
--   - Ràng buộc duy nhất: receipt_no và (student_id, idempotency_key).
-- =====================================================================
CREATE TABLE RECEIPTS (
    receipt_id      BIGINT      NOT NULL AUTO_INCREMENT            COMMENT 'Mã giao dịch & biên lai',
    receipt_no      VARCHAR(50) NOT NULL                           COMMENT 'Số biên lai (BL-2026.2-xxxxxx)',
    invoice_id      BIGINT      NOT NULL                           COMMENT 'Hóa đơn tương ứng',
    student_id      BIGINT      NOT NULL                           COMMENT 'Sinh viên nộp học phí',
    amount          BIGINT      NOT NULL                           COMMENT 'Số tiền thu một lần (VND)',
    idempotency_key VARCHAR(64) NOT NULL                           COMMENT 'Khóa chống thanh toán trùng',
    payment_method  VARCHAR(50) NOT NULL DEFAULT 'SIMULATED'       COMMENT 'Phương thức thanh toán',
    issued_at       DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Thời điểm nộp & phát hành biên lai',
    receipt_data    JSON        NOT NULL                           COMMENT 'Snapshot dữ liệu biên lai bất biến (JSON)',
    PRIMARY KEY (receipt_id),
    UNIQUE KEY uq_receipts_receipt_no (receipt_no),
    UNIQUE KEY uq_receipts_student_key (student_id, idempotency_key),
    KEY ix_receipts_student (student_id),
    KEY ix_receipts_invoice (invoice_id),
    CONSTRAINT fk_receipts_invoice FOREIGN KEY (invoice_id) REFERENCES TUITION_INVOICES (invoice_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_receipts_student FOREIGN KEY (student_id) REFERENCES STUDENTS (student_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_receipts_amount CHECK (amount > 0)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT 'Giao dịch thanh toán học phí một lần & Biên lai điện tử';
