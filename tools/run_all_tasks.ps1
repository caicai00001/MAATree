# MAATree 全任务回归脚本：按 interface 顺序逐个执行 12 个任务
# 用法: powershell -File tools\run_all_tasks.ps1 [-Device "127.0.0.1:16416"] [-Resource "官服|B服"]
param(
    [string]$Device = "127.0.0.1:16416",
    [string]$Resource = "",       # 留空则使用 maactl 已保存配置
    [string]$Assets = "e:\python_test\MAATree\assets",
    [string]$LibDir = "e:\python_test\MAATree\deps\bin",
    [string]$LogRoot = "e:\python_test\MAATree\debug_maactl"
)

$tasks = @(
    "启动游戏",
    "每日物资",
    "探索活动及每日奖励领取",
    "领取邮件",
    "素材关卡扫荡",
    "行会签到及捐赠",
    "9.25新版自动多人战",
    "开始自动桃园乡",
    "自动神眠",
    "自动推图(请前往能看到未通关关卡的地方再开始运行)",
    "每日手记",
    "活动每日"
)

$summaryPath = Join-Path $LogRoot "run_all_summary.txt"
"==== MAATree 全任务回归 $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') device=$Device resource=$(if($Resource){$Resource}else{'<config>'}) ====" | Out-File $summaryPath -Encoding utf8

$results = @()
foreach ($t in $tasks) {
    $safeName = $t -replace '[\\/:*?"<>|()（）]', '_'
    $taskLog = Join-Path $LogRoot "task_$safeName.log"
    "[$(Get-Date -Format 'HH:mm:ss')] START  $t" | Tee-Object -FilePath $summaryPath -Append

    $args = @("run", "-t", $t, "-if", $Assets, "--lib-dir", $LibDir, "-a", $Device, "-log", $taskLog)
    if ($Resource) { $args += @("-r", $Resource) }

    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    & maactl @args 2>&1 | Out-Null
    $exit = $LASTEXITCODE
    $sw.Stop()

    $status = if ($exit -eq 0) { "SUCCESS" } else { "FAIL($exit)" }
    $line = "[$(Get-Date -Format 'HH:mm:ss')] $status  $t  ($([int]$sw.Elapsed.TotalSeconds)s)"
    $line | Tee-Object -FilePath $summaryPath -Append
    $results += [pscustomobject]@{ Task=$t; Status=$status; Seconds=[int]$sw.Elapsed.TotalSeconds }
}

"" | Out-File $summaryPath -Append
"==== 汇总 ====" | Out-File $summaryPath -Append
$results | Format-Table -AutoSize | Out-String | Out-File $summaryPath -Append
$ok = ($results | Where-Object { $_.Status -eq "SUCCESS" }).Count
"完成: $ok / $($results.Count) 成功" | Out-File $summaryPath -Append
Get-Content $summaryPath
