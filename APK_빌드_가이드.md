# APK 빌드 가이드

## 방법 1: WSL (Windows Subsystem for Linux) 사용 (권장)

### 1단계: WSL 설치

1. PowerShell을 **관리자 권한**으로 실행
2. 다음 명령어 실행:
```powershell
wsl --install
```
3. 컴퓨터 재시작

### 2단계: Ubuntu에서 Buildozer 설치

1. Ubuntu 터미널 열기
2. 필요한 패키지 설치:
```bash
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
```

3. Buildozer 설치:
```bash
pip3 install --user buildozer
export PATH=$PATH:~/.local/bin
```

4. 프로젝트 폴더로 이동:
```bash
cd /mnt/c/Users/PC/Desktop/음성변환
```

### 3단계: APK 빌드

```bash
buildozer android debug
```

**첫 빌드는 30분~1시간 정도 소요됩니다** (의존성 다운로드 포함)

### 4단계: APK 파일 위치

빌드 완료 후:
```
bin/voicetotext-0.1-arm64-v8a_armeabi-v7a-debug.apk
```

---

## 방법 2: Google Colab 사용 (온라인, 무료)

### 1단계: Google Colab 열기

1. https://colab.research.google.com 접속
2. 새 노트북 생성

### 2단계: 다음 코드 실행

```python
# Buildozer 설치
!pip install buildozer

# 프로젝트 파일 업로드
from google.colab import files
uploaded = files.upload()

# main.py와 buildozer.spec 파일 업로드 필요
```

### 3단계: 빌드 실행

```bash
!buildozer android debug
```

---

## 방법 3: GitHub Actions 사용 (자동화)

GitHub에 프로젝트를 올리고 GitHub Actions로 자동 빌드하는 방법도 있습니다.

---

## 방법 4: Linux 가상머신 사용

VirtualBox나 VMware에 Ubuntu를 설치하고 그 안에서 빌드하는 방법입니다.

---

## 빠른 테스트 (PC에서만)

APK 없이 PC에서 테스트하려면:

```bash
pip install kivy pyjnius plyer
python main.py
```

---

## 문제 해결

### "buildozer: command not found"
```bash
export PATH=$PATH:~/.local/bin
# 또는
~/.local/bin/buildozer android debug
```

### "Permission denied"
```bash
chmod +x ~/.local/bin/buildozer
```

### 메모리 부족
- WSL 메모리 제한 증가 필요
- 또는 더 강력한 컴퓨터 사용

---

## 추천 방법

**Windows 사용자**: 방법 1 (WSL)을 가장 추천합니다.
- 무료
- 로컬에서 빌드 가능
- 빠른 반복 빌드 가능




