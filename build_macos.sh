#!/bin/bash

set -e

PROJECT_NAME="MouseShare"
VERSION="1.0.0"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$SCRIPT_DIR/build"
DIST_DIR="$SCRIPT_DIR/dist"

echo "========================================"
echo "  Mouse Share - macOS 打包脚本"
echo "  版本: $VERSION"
echo "========================================"
echo ""

echo "[1/5] 清理旧的构建文件..."
rm -rf "$BUILD_DIR" "$DIST_DIR"
echo "  已清理"
echo ""

echo "[2/5] 检查依赖..."
if ! command -v pyinstaller &> /dev/null; then
    echo "  正在安装 PyInstaller..."
    pip install pyinstaller
fi
echo "  依赖检查完成"
echo ""

echo "[3/5] 开始打包（目录模式）..."
pyinstaller --windowed \
    --noconfirm \
    --name "$PROJECT_NAME" \
    --osx-bundle-identifier "com.mouseshare.app" \
    --collect-all pynput \
    --collect-all pyautogui \
    --collect-submodules PyQt5 \
    --hidden-import PyQt5.sip \
    "$SCRIPT_DIR/run.py"
echo "  打包完成"
echo ""

echo "[4/5] 生成 .app 应用..."
if [ -f "$DIST_DIR/$PROJECT_NAME.app/Contents/MacOS/$PROJECT_NAME" ]; then
    echo "  .app 应用已生成"
else
    echo "  警告: 未找到 .app 应用"
fi
echo ""

echo "[5/5] 验证构建结果..."
if [ -d "$DIST_DIR/$PROJECT_NAME.app" ]; then
    APP_SIZE=$(du -sh "$DIST_DIR/$PROJECT_NAME.app" | cut -f1)
    echo "  ✓ 应用名称: $PROJECT_NAME.app"
    echo "  ✓ 应用大小: $APP_SIZE"
    echo "  ✓ 输出位置: $DIST_DIR/$PROJECT_NAME.app"
else
    echo "  ✗ 构建失败，未找到应用文件"
    exit 1
fi
echo ""

echo "========================================"
echo "  打包完成！"
echo "  应用位于: $DIST_DIR/$PROJECT_NAME.app"
echo "  双击即可运行"
echo "========================================"
