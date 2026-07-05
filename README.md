# Mouse Share - 跨平台键盘鼠标共享

在 Mac 和 Windows 之间共享键盘和鼠标的工具。

## 功能特性

- 键盘事件共享
- 鼠标移动、点击、滚轮事件共享
- 屏幕边缘检测，自动停止共享
- 简洁的 PyQt5 图形界面
- TCP 直连，无需服务器中转

## 快速开始

### 从源码运行

```bash
pip install -r requirements.txt
python run.py
```

### 打包发布

#### 方式一：GitHub Actions（推荐）

每次推送 `v*` 标签，自动构建 macOS 和 Windows 版本。

1. 将代码推送到 GitHub
2. 创建并推送标签：
   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```
3. 等待 Actions 构建完成，在 Releases 页面下载安装包

#### 方式二：本地打包

**macOS：**
```bash
bash build_macos.sh
```

**Windows：**
```cmd
build_windows.bat
```

## 使用方法

1. 在两台设备上分别启动程序
2. 一台选择「服务器」角色，点击「启动服务器」
3. 另一台选择「客户端」角色，输入服务器 IP 地址，点击「连接」
4. 连接成功后，服务器端的键盘鼠标输入会自动同步到客户端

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
