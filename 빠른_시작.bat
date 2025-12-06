@echo off
chcp 65001 >nul
echo ========================================
echo APK 빌드 가이드
echo ========================================
echo.
echo Windows에서 APK를 빌드하려면 WSL이 필요합니다.
echo.
echo 1. WSL 설치 확인:
echo    PowerShell을 관리자 권한으로 열고:
echo    wsl --install
echo.
echo 2. Ubuntu 터미널에서:
echo    cd /mnt/c/Users/PC/Desktop/음성변환
echo    pip3 install --user buildozer
echo    export PATH=$PATH:~/.local/bin
echo    buildozer android debug
echo.
echo 자세한 내용은 APK_빌드_가이드.md 파일을 참고하세요.
echo.
pause




