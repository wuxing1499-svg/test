@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

set PROJECT_NAME=MouseShare
set VERSION=1.0.0
set SCRIPT_DIR=%~dp0
set BUILD_DIR=%SCRIPT_DIR%build
set DIST_DIR=%SCRIPT_DIR%dist

echo ========================================
echo   Mouse Share - Windows 打包脚本
echo   版本: %VERSION%
echo ========================================
echo.

echo [1/5] 清理旧的构建文件...
if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
if exist "%DIST_DIR%" rmdir /s /q "%DIST_DIR%"
echo   已清理
echo.

echo [2/5] 检查依赖...
pyinstaller --version >nul 2>&1
if errorlevel 1 (
    echo   正在安装 PyInstaller...
    pip install pyinstaller
)
echo   依赖检查完成
echo.

echo [3/5] 开始打包（单文件模式）...
pyinstaller --onefile ^
    --windowed ^
    --name %PROJECT_NAME% ^
    --collect-all pynput ^
    --collect-all pyautogui ^
    --hidden-import PyQt5.sip ^
    "%SCRIPT_DIR%run.py"
echo   打包完成
echo.

echo [4/5] 生成 .exe 应用...
if exist "%DIST_DIR%\%PROJECT_NAME%.exe" (
    echo   .exe 应用已生成
) else (
    echo   警告: 未找到 .exe 应用
)
echo.

echo [5/5] 验证构建结果...
if exist "%DIST_DIR%\%PROJECT_NAME%.exe" (
    for %%A in ("%DIST_DIR%\%PROJECT_NAME%.exe") do set SIZE=%%~zA
    echo   ✓ 应用名称: %PROJECT_NAME%.exe
    echo   ✓ 输出位置: %DIST_DIR%\%PROJECT_NAME%.exe
) else (
    echo   ✗ 构建失败，未找到应用文件
    exit /b 1
)
echo.

echo ========================================
echo   打包完成！
echo   应用位于: %DIST_DIR%\%PROJECT_NAME%.exe
echo   双击即可运行
echo ========================================

endlocal
pause