#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="426"
SKILL_SLUG="ops-ubuntu-vps-hardening-baseline"
REPO_URL="https://github.com/vbc-official/ops-ubuntu-vps-hardening-baseline.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Thông tin truy cập VPS ban đầu" "Địa chỉ IP public, tài khoản root hoặc user mặc định của nhà cung cấp Cloud và phiên bản Ubuntu."
  printf '  - %s: %s\n' "Khóa công khai SSH (Public Key)" "Khóa Ed25519 hoặc RSA 4096-bit của kỹ sư vận hành để nạp vào ~/.ssh/authorized_keys."
  printf '  - %s: %s\n' "Danh sách cổng dịch vụ cần mở" "Cổng SSH tùy chỉnh (nếu đổi từ 22), cổng web 80/443 và dải IP quản trị tin cậy (nếu giới hạn theo IP)."
  printf '  - %s: %s\n' "Chính sách cảnh báo & cập nhật" "Khung giờ cho phép tự động khởi động lại (nếu cần) khi unattended-upgrades vá kernel."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Tài khoản sudo không phải root hoạt động ổn định với SSH key Ed25519."
  printf '%s\n' "2. [ ] Tệp /etc/ssh/sshd_config.d/99-hardening.conf đã vô hiệu hóa root login và password login."
  printf '%s\n' "3. [ ] UFW đang active ở chế độ deny incoming mặc định, chỉ mở các cổng đã phê duyệt."
  printf '%s\n' "4. [ ] Fail2ban và unattended-upgrades đang chạy ổn định, đã kiểm tra log không báo lỗi."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
