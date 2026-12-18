#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
