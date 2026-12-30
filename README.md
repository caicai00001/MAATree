<!-- markdownlint-disable MD033 MD041 -->
> [!IMPORTANT]
> **仓库迁移通知**：由于原仓库账号原因，本项目已正式迁移至新组织仓库 **[MAATree/MAATree](https://github.com/MAATree/MAATree)**，本仓库（`caicai00001/MAATree`）将不再继续维护。
> - 新仓库主页：https://github.com/MAATree/MAATree
> - 最新版下载：https://github.com/MAATree/MAATree/releases
> - 问题反馈（Issues）：https://github.com/MAATree/MAATree/issues
>
> 老用户在客户端内更新至本仓库最后一个过渡版本后，后续检查更新将自动切换至新仓库。

<div align="center">

<img alt="LOGO" src="img/图标.png" width="256" height="256" />

# MAATree

基于全新架构的 悠久之树小助手。图像技术 + 模拟控制，解放双手！  
由 [MaaFramework](https://github.com/MaaXYZ/MaaFramework) 强力驱动！  
<a href="https://github.com/MAATree/MAATree" target="_blank" style="font-weight: bold;">🔗 本项目 GitHub 仓库</a>

</div>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white">
  <img alt="platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-blueviolet">
  <br>
  <img alt="license" src="https://img.shields.io/github/license/MAATree/MAATree">
  <img alt="Pipeline" src="https://img.shields.io/badge/Pipeline-%23454545?logo=paddypower&logoColor=%23FFFFFF">
  <img alt="commit" src="https://img.shields.io/github/commit-activity/m/MAATree/MAATree">
  <img alt="stars" src="https://img.shields.io/github/stars/MAATree/MAATree?style=social">
</p>

<div align="center">

[简体中文](./README.md)

</div>

---

## 功能列表

- 支持自动领取`每日物资`（含在线奖励）、`每日手记`、`探索活动`（探求者之书/器灵讨伐书）、`每日任务`及`邮件`奖励

- 支持自动完成每日`月卡扫荡`（特许关卡一键扫荡）

- 支持自动完成每日`行会签到及捐赠`

- 支持自动完成每日`素材关卡扫荡`（支持自选关卡及体力设置）

- 支持自动完成`活动每日`任务与奖励领取

- 支持自动采购`高难商店`门票（紧那罗 / 终焉之影 / 真源神使）及`商店购买`（收藏列表等）

- 支持自动重复刷`多人战斗`关卡（支持选图、连战次数、紧那罗击退战等）

- 支持自动重复刷`星垣异闻讨伐`（自动多轮 300 连战、支援选择、卡死重启恢复）

- 支持自动重复刷`神眠之地`及自动领取`神狱桃园乡`奖励

- 支持`自动推图`（自动推进未通关的主线与活动关卡，以及困难/极难扫荡）

- 支持`自动补体` `自动建房` `卡死重启` `掉线重连` `自动跨夜`

- 支持`官服 / B服`资源切换，提供 `Windows / 模拟器 / Android APK` 多端支持

---

## 使用交流/问题反馈/功能建议

本项目目前缺少开发和测试人员，难免可能存在bug或者功能不完善的地方

如果使用中遇到bug或有其他功能建议欢迎提issue

反馈问题请附上日志文件(助手中导出) ***.zip

同时也欢迎大佬提供PR帮忙完善本项目，谢谢！

---

## 使用说明

- [新手上路](./docs/zh_cn/manual/新手上路.md)(**使用前必看**)
- [MaaPiCli使用说明](./docs/zh_cn/manual/MaaPiCli.md)
- [连接设置](./docs/zh_cn/manual/连接设置.md)
- [常见问题](./docs/zh_cn/manual/常见问题.md)
- 更多文档请前往 [MaaFramework](https://github.com/MaaXYZ/MaaFramework) 主仓库查看

### PC 端纯资源包 / 增量更新说明

从对应 Release 起，除完整客户端压缩包外，还会额外附带两个小体积资源包（支持在 MFAAvalonia 中直接拖放更新）：

- **`MAATree-resource-<tag>.zip`**（全量纯资源包，约 21.5 MB）：包含完整 `interface.json + interface/ + resource/`（含单份 OCR 模型），**支持任意旧版本跨级更新**，下载后直接拖入 MFAAvalonia 窗口确认即可。
- **`MAATree-resource-patch-<tag>.zip`**（增量补丁包，通常数 KB~数百 KB）：包含 `changes.json` 与本版变更文件，**仅适用于从紧邻上一版本升级**（同样拖入 MFAAvalonia 窗口即可；若跨多个版本请改用全量纯资源包）。

---

## Android APK 签名校验

从正式签名版本起，Android APK 使用固定 Release 证书签名，官方签名证书 SHA-256 指纹如下（下载后可自行核对）：

```text
E9:00:15:24:B2:78:2E:48:B6:B3:80:31:CB:BD:D1:CB:DD:98:31:29:8D:0F:20:CD:B8:FF:72:80:57:61:C3:69
```

> 若此前安装过 `v2.6.8` 及更早使用 Android Debug 签名的 APK，首次升级正式签名版前请先卸载旧版本（之后同证书版本可直接覆盖升级）。

---

## 声明

本软件免费开源，仅供学习交流使用。开发者团队拥有本项目的最终解释权。

本软件仅通过游戏提供的用户界面与游戏程序进行交互，不会以任何形式读取或修改游戏的文件或代码。

使用本软件产生的任何问题或后果与本软件及开发者团队无关。任何商家利用本软件提供代练等商业服务所产生的任何问题或后果，与本软件及开发者团队无关。

下载并使用本软件即表示您已阅读并同意上述声明。

---

## 鸣谢

本项目由 **[MaaFramework](https://github.com/MaaXYZ/MaaFramework)** 强力驱动！  
UI 由 [MFAAvalonia](https://github.com/SweetSmellFox/MFAAvalonia)大力支持！

感谢以下开发者对本项目作出的贡献:

[![Contributors](https://contrib.rocks/image?repo=MAATree/MAATree&max=1000)](https://github.com/MAATree/MAATree/graphs/contributors)

---

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=MAATree/MAATree&type=Date)](https://www.star-history.com/#MAATree/MAATree&Date)
