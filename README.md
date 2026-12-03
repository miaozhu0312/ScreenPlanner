# 屏幕规划器 · Screen Planner

Windows 多显示器工作区规划工具。把显示器划分为主工作区、副工作区、组件区与操作区，让常用窗口和记录工具并排留在桌面上。

A Windows multi-monitor workspace planner. Divide each display into a main workspace, side workspaces, component zones, and a control panel so everyday windows and tools stay within reach.

## 演示截图 / Screenshots

主工作区桌面与剪贴板记录已打码，布局面板保留用于展示分区方式。

The desktop contents and clipboard history are redacted in these screenshots; planner UI remains visible.

![Workspace overview](docs/images/workspace-overview-redacted.png)

![Workspace boundary settings](docs/images/workspace-settings-redacted.png)

## v1.0 功能

- 按显示器选择单屏或多屏分区；各屏独立保存布局。
- 调整主工作区宽高，副工作区可配置为一个或两个区域。
- 将已打开的窗口放入副工作区，并限制在对应屏幕分区内。
- 自定义多个组件区：待办清单、日历、TXT 书架与阅读进度、剪贴板记录、日报。
- 浅色与暗色主题。
- TXT 阅读位置、组件内容与布局保存到本机。

## 下载与运行

1. 打开 GitHub Releases，下载 `ScreenPlanner-v1.0.0-windows-x64.zip`。
2. 解压整个压缩包，保留程序旁边的 `_internal` 文件夹。
3. 运行 `ScreenPlanner.exe`。
4. 首次使用可在操作区进入“显示器”选择要分区的屏幕，再在“工作区边界”和“副工作区”中调整布局。

程序会修改 Windows 工作区边界并移动你指定的窗口。退出程序会恢复工作区并还原已管理的窗口。建议先保存正在编辑的内容。

## 隐私与本地数据

应用不连接网络。设置、待办、阅读记录、日报和剪贴板历史保存在 `%LOCALAPPDATA%\\ScreenPlanner`。启用剪贴板组件时，运行中的应用会自动记录文本剪贴板变化；记录仅保存在本机。

## 从源码构建

需要 Windows x64、Python 3.12（含 Tkinter）和 PyInstaller：

```powershell
python -m pip install pyinstaller
python -m PyInstaller --noconfirm ScreenPlannerOnedir.spec
```

构建产物位于 `dist/ScreenPlanner/`，请整体分发该目录，不要单独移动 EXE。

## 支持平台

Windows 10/11 x64。应用使用 Windows 多显示器、窗口管理和 AppBar 接口；其他操作系统不受支持。

## 版本

查看 [CHANGELOG.md](CHANGELOG.md) 与 [GitHub Releases](https://github.com/miaozhu0312/ScreenPlanner/releases)。

---

# Screen Planner

A Windows desktop utility for arranging multi-monitor workspaces and keeping frequently used windows and personal tools visible.

See the Chinese sections above for v1.0 features, installation, privacy, and build instructions.

## 许可证 / License

尚未指定许可证。仓库公开可见，但目前不授予额外的复制、修改或再分发许可。

