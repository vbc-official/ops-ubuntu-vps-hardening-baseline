#!/usr/bin/env python3
"""Python runner and input validator for ops-ubuntu-vps-hardening-baseline."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "426",
  "slug": "ops-ubuntu-vps-hardening-baseline",
  "title": "Gia cố bảo mật cơ bản Ubuntu VPS mới (SSH key, UFW, Fail2ban, unattended)",
  "description": "Hướng dẫn thiết lập đường cơ sở bảo mật cho Ubuntu VPS mới khởi tạo: tạo tài khoản quản trị sudo không phải root, xác thực SSH bằng khóa Ed25519, cấu hình tường lửa UFW, cài đặt Fail2ban chống dò mật khẩu và bật cập nhật bảo mật tự động.",
  "category": "Hạ tầng Cloud, VPS, DevOps & SecOps",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Thông tin truy cập VPS ban đầu",
      "detail": "Địa chỉ IP public, tài khoản root hoặc user mặc định của nhà cung cấp Cloud và phiên bản Ubuntu."
    },
    {
      "field": "Khóa công khai SSH (Public Key)",
      "detail": "Khóa Ed25519 hoặc RSA 4096-bit của kỹ sư vận hành để nạp vào ~/.ssh/authorized_keys."
    },
    {
      "field": "Danh sách cổng dịch vụ cần mở",
      "detail": "Cổng SSH tùy chỉnh (nếu đổi từ 22), cổng web 80/443 và dải IP quản trị tin cậy (nếu giới hạn theo IP)."
    },
    {
      "field": "Chính sách cảnh báo & cập nhật",
      "detail": "Khung giờ cho phép tự động khởi động lại (nếu cần) khi unattended-upgrades vá kernel."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Cập nhật hệ điều hành và tạo tài khoản quản trị sudo",
      "actions": [
        "Chạy apt update && apt upgrade -y để vá toàn bộ lỗ hổng gói phần mềm hiện có và thiết lập múi giờ chuẩn (timedatectl set-timezone Asia/Ho_Chi_Minh).",
        "Tạo user quản trị riêng (adduser deploy), thêm vào nhóm sudo (usermod -aG sudo deploy) và nạp public key vào /home/deploy/.ssh/authorized_keys với quyền chmod 700/600."
      ]
    },
    {
      "stepTitle": "Gia cố cấu hình SSH Daemon (sshd_config)",
      "actions": [
        "Tạo file cấu hình ưu tiên /etc/ssh/sshd_config.d/99-hardening.conf: đặt PermitRootLogin no, PasswordAuthentication no, PubkeyAuthentication yes và MaxAuthTries 3.",
        "Kiểm tra cú pháp bằng sshd -t, khởi động lại dịch vụ ssh và mở một phiên terminal mới kiểm chứng đăng nhập thành công bằng key trước khi đóng phiên root cũ."
      ]
    },
    {
      "stepTitle": "Thiết lập tường lửa UFW theo nguyên tắc mặc định từ chối",
      "actions": [
        "Đặt chính sách mặc định ufw default deny incoming và ufw default allow outgoing.",
        "Mở chính xác cổng SSH (ufw limit 22/tcp hoặc cổng tùy chỉnh để chống brute-force) cùng cổng 80/tcp, 443/tcp rồi bật ufw enable và kiểm tra bằng ufw status verbose."
      ]
    },
    {
      "stepTitle": "Triển khai Fail2ban ngăn chặn tấn công dò quét",
      "actions": [
        "Cài đặt fail2ban và tạo /etc/fail2ban/jail.local bật jail [sshd] với maxretry = 5, findtime = 10m, bantime = 1h (hoặc tăng dần theo bantime.increment).",
        "Khởi động lại fail2ban và kiểm tra trạng thái hoạt động bằng fail2ban-client status sshd."
      ]
    },
    {
      "stepTitle": "Kích hoạt cập nhật bảo mật tự động (unattended-upgrades)",
      "actions": [
        "Cài đặt gói unattended-upgrades và chạy dpkg-reconfigure -plow unattended-upgrades để tự động tải và cài bản vá bảo mật hàng ngày.",
        "Cấu hình /etc/apt/apt.conf.d/50unattended-upgrades để dọn gói thừa và kiểm soát tùy chọn Automatic-Reboot cùng giờ khởi động lại an toàn (ví dụ 03:00 sáng)."
      ]
    }
  ],
  "rules": [
    "Nguyên tắc Không khóa nhầm mình (Zero Lockout Rule): luôn giữ nguyên phiên SSH root đang mở cho đến khi xác nhận user mới đăng nhập được bằng SSH key ở một cửa sổ terminal độc lập.",
    "Quy tắc quyền tệp SSH: thư mục ~/.ssh bắt buộc chmod 700, tệp authorized_keys bắt buộc chmod 600, sai quyền khiến sshd từ chối xác thực khóa.",
    "Nguyên tắc Tối thiểu bề mặt tấn công: chỉ mở các cổng thực sự phục vụ ứng dụng; mọi cổng quản trị nội bộ (PostgreSQL 5432, Redis 6379) phải bind 127.0.0.1 hoặc mạng VPN."
  ],
  "pitfalls": [
    "Bật PasswordAuthentication no trước khi kiểm tra SSH key hoạt động, dẫn đến mất hoàn toàn quyền truy cập VPS và phải cứu hộ qua VNC Console.",
    "Quên mở cổng SSH trong UFW trước khi chạy ufw enable khiến kết nối bị ngắt ngay lập tức.",
    "Mở cổng Docker (publish 0.0.0.0:5432:5432) làm Docker tự chèn rule iptables đi vòng qua UFW, vô tình phơi bày database ra Internet."
  ],
  "checklist": [
    "Tài khoản sudo không phải root hoạt động ổn định với SSH key Ed25519.",
    "Tệp /etc/ssh/sshd_config.d/99-hardening.conf đã vô hiệu hóa root login và password login.",
    "UFW đang active ở chế độ deny incoming mặc định, chỉ mở các cổng đã phê duyệt.",
    "Fail2ban và unattended-upgrades đang chạy ổn định, đã kiểm tra log không báo lỗi."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
