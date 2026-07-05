# Mouse Share - 跨平台键盘鼠标共享

在 Mac 和 Windows 之间共享键盘和鼠标的工具。

## 功能特性

- 键盘事件共享
- 鼠标移动、点击、滚轮事件共享
- 屏幕边缘检测，自动停止共享
- 简洁的 PyQt5 图形界面
- TCP 直连，无需服务器中转
- GitHub Actions 自动构建，同时产出 macOS + Windows 安装包

## 快速开始

### 从源码运行

```bash
pip install -r requirements.txt
python run.py
```

### 下载预构建版本

前往 [Releases](https://github.com/yourusername/mouse_share/releases) 页面下载最新版本：

| 平台 | 文件 |
|------|------|
| macOS | `MouseShare-x.x.x-macOS.dmg` |
| Windows | `MouseShare-x.x.x-Windows.exe` |

## 自动构建（GitHub Actions）

项目配置了完整的 CI/CD 流水线，每次提交自动测试，打标签自动发布。

### CI 持续集成

触发条件：推送到 `main` / `develop` 分支，或提交 Pull Request

- ✅ 运行单元测试
- ✅ 构建 macOS 应用（验证可打包）
- ✅ 构建 Windows 应用（验证可打包）
- 📦 构建产物作为 Artifacts 上传，可下载测试

### Release 发布

触发条件：推送 `v*` 标签（如 `v1.0.0`）

- 📦 构建 macOS `.app` + `.dmg`
- 📦 构建 Windows `.exe`
- 🚀 自动创建 GitHub Release，附带安装包

### 发布新版本

```bash
# 确保代码已提交
git status

# 打版本标签
git tag v1.0.0

# 推送标签（触发 Release 构建）
git push origin v1.0.0
```

然后在 GitHub 仓库的 **Actions** 页面可以看到构建进度，完成后在 **Releases** 页面下载安装包。

### 手动触发构建

也可以在 GitHub 仓库的 Actions 页面手动触发：
1. 进入 **Actions** 标签页
2. 选择 **Release** workflow
3. 点击 **Run workflow** → 选择分支 → 运行

## 本地打包

### macOS

```bash
bash build_macos.sh
```

### Windows

```cmd
build_windows.bat
```

## 使用方法

1. 在两台设备上分别启动程序
2. 一台选择「服务器」角色，点击「启动服务器」
3. 另一台选择「客户端」角色，输入服务器 IP 地址，点击「连接」
4. 连接成功后，服务器端的键盘鼠标输入会自动同步到客户端

## 部署到 GitHub 的步骤

1. **创建 GitHub 仓库**
   - 登录 GitHub，点击「New repository」
   - 仓库名建议：`mouse_share`
   - 选择 Public 或 Private 均可
   - **不要**勾选初始化 README、.gitignore、License

2. **推送代码**
   ```bash
   git remote add origin https://github.com/你的用户名/mouse_share.git
   git push -u origin main
   ```

3. **验证 CI**
   - 推送后进入仓库的 **Actions** 页面
   - 应该能看到 **CI** workflow 正在运行
   - 等待测试和构建全部通过（绿色对勾）

4. **发布第一个版本**
   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```
   - 进入 **Actions** 页面，查看 **Release** workflow
   - 构建完成后，**Releases** 页面会出现 v1.0.0 版本

## 系统要求

- Python 3.8+
- macOS 10.14+ / Windows 10+

## macOS 权限设置

首次运行时，需要在「系统设置 → 隐私与安全性 → 辅助功能」中授予应用权限，否则无法监听键盘和鼠标事件。

## 技术栈

- **事件监听**：pynput
- **输入模拟**：pyautogui
- **GUI**：PyQt5
- **网络通信**：TCP Socket
- **打包**：PyInstaller
- **CI/CD**：GitHub Actions
