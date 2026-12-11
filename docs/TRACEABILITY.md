# CivSync — Requirements Traceability (WBS 5.1, 5.2, 5.3)

Every requirement below points to the code that implements it and the automated test that proves it.
Requirement numbers are from the Chapter 3 draft (FR-01 … FR-35, NFR-01 … NFR-04).

Status labels: **Tested** = implemented, and an automated test ran and passed (backend: `python manage.py test`,
119 tests, run on 11 Dec 2026). **Partly** = only the part named is done. **Proposed** = new requirement
that needs team/supervisor approval before it is added to Chapter 3.

Test file abbreviations: `acc/` = `backend/accounts/tests/`, `cat/` = `backend/catalog/tests/`,
`rep/` = `backend/reports/tests/`, `core/` = `backend/core/tests/`.

## Functional requirements

| Req | Requirement (short) | Business logic (Layer 3) | API (Layer 2) | Screen (Layer 1) | Proof (tests) | Status |
|-----|---------------------|--------------------------|---------------|------------------|---------------|--------|
| FR-01 | Log in with email + password (all roles) | `accounts/services/authentication.py` | `POST /api/auth/login/` | `pages/auth/LoginPage.tsx` | `acc/test_auth_api.py` `LoginLogoutTests` | Tested |
| FR-02 | Password recovery | `accounts/services/passwords.py` `request_reset`, `confirm_reset` | `POST /api/auth/password-reset/`, `.../confirm/` | `ForgotPasswordPage`, `ResetPasswordPage` | `acc/test_auth_api.py` `PasswordResetTests` | Partly: by **email** only (Chapter 3 also says mobile number — SMS is not implemented; decide whether to remove "or mobile number") |
| FR-03 | Functions according to role | `accounts/api/permissions.py` `HasRole` | every view's `permission_classes` | `auth/RequireAuth.tsx` | `acc/test_models.py` `RolePermissionTests`; `cat/` `AdminOnlyTests`; `rep/` `test_only_citizens_can_submit` | Tested |
| FR-04 | Citizen registers (name, email, mobile, password) | `accounts/services/registration.py` `register_citizen` | `POST /api/auth/register/` | `RegisterPage.tsx` | `acc/test_auth_api.py` `RegisterTests` | Tested |
| FR-05 | Browse categories + subcategories with descriptions | `catalog/services/citizen_info.py` `categories` | `GET /api/catalog/categories/` | `SubmitReportPage.tsx` (category list + description) | `cat/` `test_citizen_sees_only_active_categories_with_subcategories` | Tested |
| FR-06 | See responsible department + service info for a category | `citizen_info.responsible_departments` | `GET /api/catalog/categories/<id>/departments/?area=` | "Responsible department" box on `SubmitReportPage` | `cat/` `CitizenInformationTests` (3 tests) | Tested |
| FR-07 | Submit issue: category + description | `reports/services/submission.py` `submit_report` | `POST /api/reports/` | `SubmitReportPage.tsx` | `rep/` `SubmitReportTests` | Tested |
| FR-08 | Provide the location | `submission._check_location` (inside service region) | same | `components/MapPicker.tsx` | `test_location_is_saved`, `test_location_outside_service_region_rejected`, `test_missing_location_rejected` | Tested |
| FR-09 | Save report + unique reference | `reports/data/repositories.py` `create_report` (CS-YYYY-NNNNNN) | same | `ReportDetailPage.tsx` | `test_citizen_submits_report_and_gets_unique_reference` | Tested |
| FR-10 | View status and progress updates | `submission.get_report_for` + `ReportStatusChange` history | `GET /api/reports/<id>/` | `ReportDetailPage.tsx` (Progress) | `test_detail_shows_status_history`, `test_status_history_starts_with_submitted` | Partly: only "Submitted" exists until routing (5.4) and officer workflow (5.5) add statuses |
| FR-11 | View previous reports | `submission.my_reports` | `GET /api/reports/mine/` | `MyReportsPage.tsx` | `MyReportsTests` | Tested |
| FR-21 | (evidence part) evidence stored and viewable | `reports/services/evidence.py` | `GET /api/reports/<id>/photos/<pid>/` | photos on `ReportDetailPage` | `rep/` `EvidencePhotoTests` (9 tests) | Partly: storage + owner/admin access done; officer access comes with tasks (5.5) |
| FR-29 | Admin manages departments | `catalog/services/departments.py` | `/api/admin/departments/` | `AdminConfigPage` → Departments | `cat/` `DepartmentTests` | Tested |
| FR-30 | Admin manages officer accounts | `accounts/services/officers.py` | `/api/admin/officers/` | `AdminOfficersPage.tsx` | `acc/test_auth_api.py` `OfficerManagementTests` | Tested |
| FR-31 | Admin manages categories + subcategories | `catalog/services/configuration.py` | `/api/admin/categories/`, `/api/admin/subcategories/` | `AdminConfigPage` | `cat/` `CategoryAndAreaTests` | Tested |
| FR-32 | Admin manages service areas | same | `/api/admin/service-areas/` | `AdminConfigPage` | `test_create_and_deactivate_service_area`, `test_duplicate_area_name_rejected` | Tested |
| FR-33 | Admin configures department responsibilities | `configuration._check_rule` (one primary, no duplicates) | `/api/admin/rules/` | `AdminConfigPage` → Responsibility rules | `cat/` `ResponsibilityRuleTests` (6 tests) | Tested |
| **FR-36 (proposed)** | Verify the citizen's email with a one-time code before first login | `accounts/services/otp.py`, `registration.verify_email`, `resend_code` | `POST /api/auth/verify-email/`, `.../resend/` | `VerifyEmailPage.tsx` | `acc/test_email_verification.py` (13 tests) | Tested — **needs approval** to be added to Chapter 3 |

FR-12 to FR-20, FR-22 to FR-28, FR-34, FR-35: not started (WBS 5.4 – 5.9).

## Non-functional requirements

| Req | What is implemented | Proof |
|-----|---------------------|-------|
| NFR-01 Security and authorization | Deny by default (DRF `IsAuthenticated`); role classes on every endpoint; 404 for other people's reports; temporary-password lock; CSRF on all state changes; per-IP/per-user rate limits; session ID renewed at login; security headers (X-Frame-Options DENY, nosniff, Referrer-Policy); security event log without secrets; evidence files never public | `acc/test_security.py`, `acc/test_auth_api.py` `CsrfTests`, `rep/` `test_owner_can_download_photo_but_other_citizen_and_officer_cannot`, `test_media_folder_is_not_public` |
| NFR-02 Password protection | PBKDF2 hashing; Django password rules; reset links single-use and expire in 1 hour; emails never contain passwords; OTP stored only as HMAC-SHA256 hash, 10-min expiry, 5 attempts | `test_password_is_stored_as_pbkdf2_hash`, `PasswordResetTests`, `test_code_is_stored_only_as_a_hash`, `test_expired_code_is_rejected`, `test_code_dies_after_five_wrong_attempts` |
| NFR-03 Usability | Consistent wording (Report / reference / status), clear errors under each field, emergency notice on every screen | e2e browser check (12 steps, 11 Dec 2026) — manual evidence, screenshots |
| NFR-04 Performance | Not measured yet (needs the agreed test workload) | — |

## Architecture

| Claim in the report | Proof |
|---------------------|-------|
| 5-layer layered architecture, each layer only uses the one below | `core/tests/test_architecture.py` (fails if any `api/` file imports `data/`, etc.) |
| Report, incident and task are separate entities | `reports/data/models.py` has only `Report`; incidents/tasks will be separate tables (WBS 5.4) |
| AI never decides responsibility | Responsibility comes only from `ResponsibilityRule` rows set by the administrator (FR-33) |

## Open points to decide (not hidden)

1. **FR-02 "or mobile number"** — only email recovery is implemented. Remove the phrase or plan SMS (cost + provider).
2. **FR-36** — email verification is new; approve and add to Chapter 3, or remove.
3. **Service area method** — the citizen currently *chooses* the area from a list; the map pin is stored but not used
   to find the area (real boundaries are not available). Confirm this with the supervisor.
4. **Demo responsibilities** in `seed_demo_config` are assumptions (e.g. cantonment boards handle all five categories
   in cantonment areas). Verify before presenting them as real.
5. **Real email sending** — development prints emails in the terminal; SMTP setup is needed for the demo if a real
   inbox should receive the code.
