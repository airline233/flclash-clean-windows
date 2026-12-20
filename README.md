# FlClash Clean (Windows)

基于 [concord-net/FlClash](https://github.com/concord-net/FlClash)（及子模块 [chen08209/prism_ui](https://github.com/chen08209/prism_ui)）的非官方 Windows UI 调整构建仓库。以 Patch 方式跟随上游更新，不直接维护上游分叉源码。

> 声明：本项目为第三方非官方构建，原项目版权归 `concord-net/FlClash` 与 `chen08209/prism_ui` 原作者所有。本项目及其发布的二进制产物与补丁源码均遵循 **GPL-3.0** 许可证发布，且每次 Release 均随安装包附带完整的打补丁后对应源码压缩包（`FlClash-<tag>-patched-source.tar.gz`）。

> [!IMPORTANT]
> Gemini 拉的屎

## 目录结构

```text
.
├── .github/workflows/build-windows.yml   # 自动检测上游新版本、复用官方内核、打补丁并构建 Windows 安装包/便携包
├── patches/clean_theme.dart              # 简约浅色配色（含中性暗色兜底）
├── scripts/apply_clean_ui.py             # 跨主仓与 plugins/prism_ui 子模块的补丁脚本
├── scripts/extract_prebuilt_core.py      # 从上游官方便携包提取预编译内核并跳过内核编译
├── LICENSE                               # GNU General Public License v3.0
└── README.md
```

## 改动与构建说明

1. **复用上游预编译内核（默认开启，自动回退）**
   - 构建上游已发布的 Release tag 时，工作流自动下载同版本官方 `FlClash-*-windows-amd64-portable.zip`，按其内置 `manifest.json` 提取 `FlClashCore.exe`、`FlClashHelperService.exe` 及内核依赖库注入 `libclash/windows-x64/prebuilt/`，并将 `plugins/setup/hook/build.dart` 置为空操作（保持 `pubspec.yaml` 校验通过），跳过 Go、NASM 与 Concord 内核编译，显著缩短构建时间。
   - 若手动指定未发版分支（如 `main`）且上游无对应便携包，工作流自动回退为从源码编译内核。

2. **应用内自动更新指向本仓库（`lib/common/constant.dart`）**
   - CI构建时，将 `repository` 常量由 `concord-net/FlClash` 替换为自动读取的当前仓库 `GITHUB_REPOSITORY`。
   - Release 标签沿用与上游完全一致的语义化版本格式（如 `v0.9.6` 或 `v0.9.7-pre.2`），并在打包时传入 `--tag`，确保 FlClash 内置的 `ReleaseVersion.isPublished` 检查、`FlClash-<version>-windows-amd64-setup.exe` 文件名匹配与 `SHA256SUMS` 校验全部正常工作（安装版支持应用内一键覆盖更新）。

3. **简约浅色配色（`patches/clean_theme.dart`）**
   - 去除浅色背景上的 Material You 主色染色：页面底色为中性淡冷灰 `#F4F5F7`，卡片为纯白 `#FFFFFF`，内嵌块为 `#ECEEF2`，分割线为 `#E5E8ED`。
   - 压低容器饱和度：`primaryContainer` 改为 10% 主色叠加纯白，消除高饱和色块。
   - 统一列表前缀图标底板 `glyphFills` 为中性浅灰底 + 深灰图标（仅连接主状态保留柔和主色），默认主色从珊瑚红改为克制的冷蓝 `#2F6FED`（仍可在应用内自由换色）。
   - 深色模式同步调整为中性炭灰体系，切换深色时不会违和。

4. **全局圆角收窄（`plugins/prism_ui/lib/shape.dart`）**
   - `AppCorner` 由原版 iOS 27 大圆角收窄为克制档位：`sm 8→6`、`md 16→10`、`lg 20→12`、`xl 24→14`、`xxl 28→16`、`listGroup 26→12`、`alert 34→14`。

5. **首页大卡片缩小与圆角收紧（`lib/views/dashboard/`）**
   - 桌面网格行高（`DashboardRowHeights`）：顶行状态/速率卡 `208/176 → 176/156`，控制条 `64/56 → 54/48`，中行信息卡 `176/152 → 148/134`，底行摘要卡 `120/112 → 100/96`。
   - 卡片最大列宽与外边距：`_maxColumnWidth` `440 → 360`，桌面外边距 `16/24/24 → 14/18/18`。
   - 首页专属圆角收紧：`DashboardCorner.desktopCard` `32 → 10`、`mobileCard` `34 → 12`、`block` `20 → 8`、`tab` `16 → 8`、`tableHeader` `12 → 6`、`badge` `14 → 6`。
   - 首页卡片内边距：`LargeCardInsets.wide` `22×20 → 16×13`，紧凑态内边距 `20×16 → 14×11`。

6. **全局间距与控件尺寸（`plugins/prism_ui/lib/metrics.dart`、`lib/common/layout.dart`）**
   - 页面外边距与列表内边距：`ListInsets` 收窄至 `12~16`（原 `16~20`）。
   - 分组区块间距：`listSectionGap` 从 `35.0` 降至 `20.0`，`infoSectionSpacing` 从 `16.0` 降至 `12.0`。
   - 列表行高与留白：`listRowMinHeight` 从 `44.0` 调整为 `40.0`，单行上下内边距从 `15.5` 调整为 `11.0`，双行从 `10.0` 调整为 `8.0`，保持清晰可读与舒适点击区。
   - 顶栏与卡片间隙：`pageToolbarHeight` `72→58`，`sheetAppBarHeight` `68→56`，桌面端卡片网格间距 `cardSpacingOf` `16→10`。

## 使用方式

### 方式一：GitHub Actions 自动构建（推荐）

1. 在 GitHub 新建一个仓库，将本目录内容推送上去。
2. 在仓库 **Settings → Actions → General → Workflow permissions** 中开启 **Read and write permissions**（用于自动发布 Release）。
3. 进入 **Actions → Build FlClash Clean (Windows) → Run workflow** 即可立即构建当前上游最新正式版；此后工作流会每天自动检查上游新 tag，发现新版本即自动打补丁、打包对应源码、复用官方内核编译 Windows x64 安装包（`.exe`）和便携版（`.zip`）并发布到本仓库 Releases。

### 方式二：本地验证或构建

```bash
git clone --recursive https://github.com/concord-net/FlClash.git upstream
python3 scripts/apply_clean_ui.py --target upstream --dry-run   # 仅校验补丁点
python3 scripts/apply_clean_ui.py --target upstream             # 实际写入补丁
# 可选：若本地不想编译内核，先下载同版本官方便携包后执行：
python3 scripts/extract_prebuilt_core.py --portable-zip FlClash-0.9.6-windows-amd64-portable.zip --target upstream
```

后续按上游 README 在 Windows 环境执行 `flutter pub get` 与 `dart tool/package.dart windows` 即可。

## 许可证

本项目遵循 [GNU General Public License v3.0](LICENSE)。
