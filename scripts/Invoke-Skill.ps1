<#
.SYNOPSIS
PowerShell runner for standalone skill repository ops-ubuntu-vps-hardening-baseline.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/ops-ubuntu-vps-hardening-baseline'
)

$ErrorActionPreference = 'Stop'
$SkillId = '426'
$SkillSlug = 'ops-ubuntu-vps-hardening-baseline'
$RepoUrl = 'https://github.com/vbc-official/ops-ubuntu-vps-hardening-baseline.git'

$RequiredInputs = @(
    @{ Field = 'Thông tin truy cập VPS ban đầu'; Detail = 'Địa chỉ IP public, tài khoản root hoặc user mặc định của nhà cung cấp Cloud và phiên bản Ubuntu.' },
    @{ Field = 'Khóa công khai SSH (Public Key)'; Detail = 'Khóa Ed25519 hoặc RSA 4096-bit của kỹ sư vận hành để nạp vào ~/.ssh/authorized_keys.' },
    @{ Field = 'Danh sách cổng dịch vụ cần mở'; Detail = 'Cổng SSH tùy chỉnh (nếu đổi từ 22), cổng web 80/443 và dải IP quản trị tin cậy (nếu giới hạn theo IP).' },
    @{ Field = 'Chính sách cảnh báo & cập nhật'; Detail = 'Khung giờ cho phép tự động khởi động lại (nếu cần) khi unattended-upgrades vá kernel.' }
)
$Checklist = @(
    'Tài khoản sudo không phải root hoạt động ổn định với SSH key Ed25519.',
    'Tệp /etc/ssh/sshd_config.d/99-hardening.conf đã vô hiệu hóa root login và password login.',
    'UFW đang active ở chế độ deny incoming mặc định, chỉ mở các cổng đã phê duyệt.',
    'Fail2ban và unattended-upgrades đang chạy ổn định, đã kiểm tra log không báo lỗi.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Gia cố bảo mật cơ bản Ubuntu VPS mới (SSH key, UFW, Fail2ban, unattended)'
            Category = 'Hạ tầng Cloud, VPS, DevOps & SecOps'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
