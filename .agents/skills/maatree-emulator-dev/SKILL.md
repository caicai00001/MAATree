---
name: maatree-emulator-dev
description: >-
  MAATree emulator debugging, 720p template/ROI calibration, pipeline node testing,
  and interface option authoring workflow for MuMuPlayer + MaaFramework.
---

# MAATree 模拟器调试与开发指南

## 1. 环境与核心工具

- **ADB 路径**：`D:\mumu\MuMuPlayer\nx_main\adb.exe`（默认设备 `127.0.0.1:16416`，先用 `adb.exe devices` 确认在线）。
- **720p 同源截图**：`python tools/screencap.py <输出路径.png> [设备地址]`
- **直连单节点 / 任务运行器**：
  ```powershell
  python tools/run_node.py <节点名>[,<节点名2>] [--pre x,y] [override.json] [设备地址]
  ```
  - 绕过容易在 `MuMuManager.exe version` 挂死的 `maactl`。
  - 默认固定使用 `AdbShell` 输入方式，避免留下 `MaaTouch` 守护进程导致幽灵点击。
  - 传入的入口必须是 **pipeline 节点名**（如 `开始多人战-9.25新版`），不能传 `interface` 任务名；`pipeline_override` 在 Python 绑定中传 `{}` 而不是 `None`。
  - 日志默认写入 `debug_maactl/pyrun/maafw.log`。

## 2. 720p 模板与 ROI 铁律

1. **严禁直接裁剪原生 adb 1080p 截图**：MaaFW 工作分辨率为 **1280×720**，而 MuMu 渲染分辨率为 **1920×1080**（1.5 倍）。所有模板裁剪与 `roi` 测量必须在 `tools/screencap.py` 生成的 720p 图上进行。
2. **Windows 中文路径写图**：`cv2.imwrite` 在含中文路径下会静默失败，统一改用 `cv2.imencode('.png', img)` + `Path.write_bytes(...)`。
3. **小尺寸开关 / 胶囊按钮防边缘误点（MaaFW 6.0+）**：对 `Common/on.png` / `Common/off.png`（55×28）、标签页、小按钮等统一使用 `"target_method": "UniformInset"`（自动避开上下左右各 1/4 边缘，在中心 50% 区域取点），无需再手算 `target_offset`。
4. **OCR 数值比较（MaaFW 6.0+）**：优先用 `"expected": "^(\\d+)$"` 搭配 `"condition": "$1 >= 500"` / `"$1 < 500"`，替代手写区间正则。

## 3. 常见游戏机制与排障坑

- **子页面超时自动回主页**：子页面约 30–60 秒无操作会自动退回主页；测试应尽量从主页入口自动导航，不要依赖“手动打开页面再慢速启动单节点”。
- **OCR 特性**：
  - 艺术字体（如月卡页标签）`det` 可能完全找不到框，直接改用 `TemplateMatch`。
  - `det` 可能丢弃单笔画字符（如 `"一键领取"` 读成 `"键领取"`），`expected` 需保留宽容变体。
- **幽灵点击排查**：若出现无人操作时的误触，用 `netstat -ano | findstr 16416` 检查是否有其他工具残留的 `adb shell` / `MaaTouch` 连接。
- **包名差异**：当前 B 服设备包名为 `com.bilibili.yjzs.bili`，而旧 `start`/`stopapp` 节点默认写的是官服 `com.orlesh.yjzs`。

## 4. 容错与异常恢复规范

- 业务节点尽量使用 `"on_error": ["ReturnMain"]` 而不是直接 `"on_error": ["stopapp"]`：`ReturnMain`（定义在 `重启控制.json`）会先尝试通过关闭弹窗/点返回主页按钮回到 `MainFlag`，只有回主页也超时失败时才会触发自身的 `"on_error": ["stopapp"]` 重启游戏。
- 仅 `重启控制.json` 内的启动/重连节点保留 `"on_error": ["stopapp"]`。

## 5. 为任务新增界面可选项（Interface Option）的标准模式

1. **Pipeline 级联节点**：
   - 将各开关节点串在目标步骤前（如 `打开off` → 各个设置节点 → `点击连战次数`）。
   - 默认不强制改动的开关设 `"enabled": false`；对应选项的 `"不修改"` case 设 `"pipeline_override": {}`。
   - `"开启"` / `"关闭"` case 通过 `pipeline_override` 设为 `"enabled": true` 并指定目标待翻转状态的模板（如要开启则匹配 `Common/off.png`，要关闭则匹配 `Common/on.png`；若已处于目标状态则不匹配并自动跳过）。
2. **选项状态验证**：按第 6.3 节先向用户确认回归方式；若仅验证 UI 开关翻转，跑完后用 `tools/screencap.py` 截图确认状态，并再跑一轮恢复原状。

## 6. 回归测试超时与防死循环规范

1. **必须设置超时通知与定时巡检**：
   - 使用 `run_command` 运行 `tools/run_node.py` 时，**务必设置 `NotificationTimeoutSeconds`**（常规单任务设为 `60`–`120` 秒，耗时较长的战斗/扫荡设为 `180` 秒），禁止无限干等后台任务完成。
   - 若后台任务超过预期时间未结束，立即用 `manage_task`（`status`）或读取 `debug_maactl/pyrun/maafw.log` 末尾确认是否在同一节点循环；确认卡死后立即 `kill` 并截图排查。
2. **避免 `[JumpBack]` 无限重置超时**：
   - 在 `[JumpBack]` 中放置“取消/关闭弹窗”等节点时，必须确保其识别目标与下层弹窗互斥（或为目标节点设置有限跳出路径），防止弹窗被上层遮挡或点击无效时无限触发 `[JumpBack]` 重置 `timeout`。
3. **回归方式确认与多轮端到端验收规范**：
   - **先询问用户回归方式**：涉及会进入战斗或消耗资源的任务，开跑前先向用户确认采用「**完整实机回归**（不跳过结算，实耗资源走完闭环）」还是「**安全回归**（用临时 `override.json` 将战斗/消耗节点覆盖为 `{"recognition": "DirectHit", "action": "DoNothing", "next": []}`，仅验证前置导航与开关翻转）」。
   - **验收口径**：若采用完整实机回归（或用户已明确测试账号资源允许），必须实跑完整真实动作与结算确认流程，**禁止仅靠 `DoNothing` 覆盖充当端到端验收**。
   - **多轮回归与发版节奏**：每次改动至少覆盖多轮不同分支/边界（如不同位置卡片、有次数态 vs 0 次数/置灰态/资源不足态），测试后清理 `debug_maactl/` 临时文件；确认全链路跑稳后再集中发版，**禁止修一个小点就频繁打 tag**。

## 7. Git 提交与同步规范

1. **Commit Message 格式**：保留 `fix:` / `feat:` / `docs:` 等前缀，**后面的更新说明统一使用中文**，让用户能直接看懂更新通知。
2. **校验与多目录同步**：修改 `assets/` 后先执行 `python tools/validate.py` 通过，再同步至 `D:\assist\MAATree-win-x86_64-local` 与 `D:\assist\MAATree-win-x86_64-v2.6.4`（涉及新增子目录时需先创建目标目录再复制）。
