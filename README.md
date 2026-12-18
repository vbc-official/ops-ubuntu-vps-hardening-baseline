# Gia cố bảo mật cơ bản Ubuntu VPS mới (SSH key, UFW, Fail2ban, unattended)

> **Nhóm chuyên môn:** Hạ tầng Cloud, VPS, DevOps & SecOps | **Kho độc lập:** `vbc-official/ops-ubuntu-vps-hardening-baseline` | **Giấy phép:** MIT

Hướng dẫn thiết lập đường cơ sở bảo mật cho Ubuntu VPS mới khởi tạo: tạo tài khoản quản trị sudo không phải root, xác thực SSH bằng khóa Ed25519, cấu hình tường lửa UFW, cài đặt Fail2ban chống dò mật khẩu và bật cập nhật bảo mật tự động.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Gia cố bảo mật cơ bản Ubuntu VPS mới (SSH key, UFW, Fail2ban, unattended)** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Vừa thuê hoặc khởi tạo một máy chủ Ubuntu LTS mới (22.04 hoặc 24.04) và cần gia cố an toàn trước khi cài đặt dịch vụ.
- Chuẩn hóa cấu hình bảo mật đồng nhất cho nhiều VPS trong doanh nghiệp theo checklist kiểm toán nội bộ.
- Phát hiện nhật ký /var/log/auth.log có nhiều lượt thử đăng nhập SSH trái phép từ IP lạ.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `ops-ubuntu-vps-hardening-baseline` để thực hiện: Gia cố bảo mật cơ bản Ubuntu VPS mới (SSH key, UFW, Fail2ban, unattended)."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Gia cố bảo mật cơ bản Ubuntu VPS mới (SSH key, UFW, Fail2ban, unattended)."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Gia cố bảo mật cơ bản Ubuntu VPS mới (SSH key, UFW, Fail2ban, unattended)."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- CIS Ubuntu Linux Benchmark (Center for Internet Security) về thiết lập hệ điều hành và dịch vụ mạng an toàn.
- NIST SP 800-123 (Guide to General Server Security) về nguyên tắc tối thiểu đặc quyền và đóng cổng dịch vụ không cần thiết.
- Tiêu chuẩn an toàn thông tin cơ bản cho hệ thống thông tin doanh nghiệp (Nghị định 85/2016/NĐ-CP và TCVN 11930:2017).

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Thông tin truy cập VPS ban đầu** | Địa chỉ IP public, tài khoản root hoặc user mặc định của nhà cung cấp Cloud và phiên bản Ubuntu. |
| **Khóa công khai SSH (Public Key)** | Khóa Ed25519 hoặc RSA 4096-bit của kỹ sư vận hành để nạp vào ~/.ssh/authorized_keys. |
| **Danh sách cổng dịch vụ cần mở** | Cổng SSH tùy chỉnh (nếu đổi từ 22), cổng web 80/443 và dải IP quản trị tin cậy (nếu giới hạn theo IP). |
| **Chính sách cảnh báo & cập nhật** | Khung giờ cho phép tự động khởi động lại (nếu cần) khi unattended-upgrades vá kernel. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Thông tin truy cập VPS ban đầu": "<Địa chỉ IP public, tài khoản root hoặc user mặc >",
  "Khóa công khai SSH (Public Key)": "<Khóa Ed25519 hoặc RSA 4096-bit của kỹ sư vận hàn>",
  "Danh sách cổng dịch vụ cần mở": "<Cổng SSH tùy chỉnh (nếu đổi từ 22), cổng web 80/>",
  "Chính sách cảnh báo & cập nhật": "<Khung giờ cho phép tự động khởi động lại (nếu cầ>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Cập nhật hệ điều hành và tạo tài khoản quản trị sudo
  - Chạy apt update && apt upgrade -y để vá toàn bộ lỗ hổng gói phần mềm hiện có và thiết lập múi giờ chuẩn (timedatectl set-timezone Asia/Ho_Chi_Minh).
  - Tạo user quản trị riêng (adduser deploy), thêm vào nhóm sudo (usermod -aG sudo deploy) và nạp public key vào /home/deploy/.ssh/authorized_keys với quyền chmod 700/600.

### Bước 2: Gia cố cấu hình SSH Daemon (sshd_config)
  - Tạo file cấu hình ưu tiên /etc/ssh/sshd_config.d/99-hardening.conf: đặt PermitRootLogin no, PasswordAuthentication no, PubkeyAuthentication yes và MaxAuthTries 3.
  - Kiểm tra cú pháp bằng sshd -t, khởi động lại dịch vụ ssh và mở một phiên terminal mới kiểm chứng đăng nhập thành công bằng key trước khi đóng phiên root cũ.

### Bước 3: Thiết lập tường lửa UFW theo nguyên tắc mặc định từ chối
  - Đặt chính sách mặc định ufw default deny incoming và ufw default allow outgoing.
  - Mở chính xác cổng SSH (ufw limit 22/tcp hoặc cổng tùy chỉnh để chống brute-force) cùng cổng 80/tcp, 443/tcp rồi bật ufw enable và kiểm tra bằng ufw status verbose.

### Bước 4: Triển khai Fail2ban ngăn chặn tấn công dò quét
  - Cài đặt fail2ban và tạo /etc/fail2ban/jail.local bật jail [sshd] với maxretry = 5, findtime = 10m, bantime = 1h (hoặc tăng dần theo bantime.increment).
  - Khởi động lại fail2ban và kiểm tra trạng thái hoạt động bằng fail2ban-client status sshd.

### Bước 5: Kích hoạt cập nhật bảo mật tự động (unattended-upgrades)
  - Cài đặt gói unattended-upgrades và chạy dpkg-reconfigure -plow unattended-upgrades để tự động tải và cài bản vá bảo mật hàng ngày.
  - Cấu hình /etc/apt/apt.conf.d/50unattended-upgrades để dọn gói thừa và kiểm soát tùy chọn Automatic-Reboot cùng giờ khởi động lại an toàn (ví dụ 03:00 sáng).

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Nguyên tắc Không khóa nhầm mình (Zero Lockout Rule): luôn giữ nguyên phiên SSH root đang mở cho đến khi xác nhận user mới đăng nhập được bằng SSH key ở một cửa sổ terminal độc lập.
- Quy tắc quyền tệp SSH: thư mục ~/.ssh bắt buộc chmod 700, tệp authorized_keys bắt buộc chmod 600, sai quyền khiến sshd từ chối xác thực khóa.
- Nguyên tắc Tối thiểu bề mặt tấn công: chỉ mở các cổng thực sự phục vụ ứng dụng; mọi cổng quản trị nội bộ (PostgreSQL 5432, Redis 6379) phải bind 127.0.0.1 hoặc mạng VPN.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Bật PasswordAuthentication no trước khi kiểm tra SSH key hoạt động, dẫn đến mất hoàn toàn quyền truy cập VPS và phải cứu hộ qua VNC Console.
- [!] Quên mở cổng SSH trong UFW trước khi chạy ufw enable khiến kết nối bị ngắt ngay lập tức.
- [!] Mở cổng Docker (publish 0.0.0.0:5432:5432) làm Docker tự chèn rule iptables đi vòng qua UFW, vô tình phơi bày database ra Internet.

### Checklist đầu ra bắt buộc
- [ ] Tài khoản sudo không phải root hoạt động ổn định với SSH key Ed25519.
- [ ] Tệp /etc/ssh/sshd_config.d/99-hardening.conf đã vô hiệu hóa root login và password login.
- [ ] UFW đang active ở chế độ deny incoming mặc định, chỉ mở các cổng đã phê duyệt.
- [ ] Fail2ban và unattended-upgrades đang chạy ổn định, đã kiểm tra log không báo lỗi.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/ops-ubuntu-vps-hardening-baseline.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\ops-ubuntu-vps-hardening-baseline` (Windows) hoặc `~/.gemini/config/plugins/ops-ubuntu-vps-hardening-baseline` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/ops-ubuntu-vps-hardening-baseline/` vào `.agents/skills/ops-ubuntu-vps-hardening-baseline` hoặc `.claude/skills/ops-ubuntu-vps-hardening-baseline`.

### Cấu trúc tệp trong Repository
```text
ops-ubuntu-vps-hardening-baseline/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/ops-ubuntu-vps-hardening-baseline/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
