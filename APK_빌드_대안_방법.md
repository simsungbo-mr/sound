# APK 빌드 대안 방법 (Ubuntu 없이)

## 방법 1: GitHub Actions (가장 추천 ⭐)

**장점**: 무료, 자동화, Windows에서 바로 가능, 설정만 하면 자동 빌드

### 1단계: GitHub에 프로젝트 업로드

1. https://github.com 에서 계정 생성 (없으면)
2. 새 저장소(repository) 생성
3. 프로젝트 파일 업로드:
   - `main.py`
   - `buildozer.spec`
   - `requirements_android.txt`

### 2단계: GitHub Actions 설정 파일 생성

프로젝트 폴더에 `.github/workflows/build.yml` 파일 생성:

```yaml
name: Build APK

on:
  workflow_dispatch:
  push:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install system dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
      
      - name: Install buildozer
        run: |
          pip3 install --user buildozer
          export PATH=$PATH:~/.local/bin
      
      - name: Build APK
        run: |
          cd ${{ github.workspace }}
          buildozer android debug
      
      - name: Upload APK
        uses: actions/upload-artifact@v3
        with:
          name: app-debug
          path: bin/*.apk
```

### 3단계: 빌드 실행

1. GitHub 저장소 페이지에서 **Actions** 탭 클릭
2. **Build APK** 워크플로우 선택
3. **Run workflow** 버튼 클릭
4. 약 30분~1시간 대기
5. 완료 후 **Artifacts**에서 APK 다운로드

---

## 방법 2: Google Colab (온라인, 무료)

**장점**: 브라우저만 있으면 됨, 무료

### 1단계: Google Colab 열기

1. https://colab.research.google.com 접속
2. 새 노트북 생성

### 2단계: 다음 코드 실행

```python
# 1. 시스템 패키지 설치
!apt-get update
!apt-get install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev

# 2. Buildozer 설치
!pip install buildozer

# 3. 프로젝트 파일 업로드
from google.colab import files
uploaded = files.upload()  # main.py, buildozer.spec, requirements_android.txt 업로드

# 4. APK 빌드
!buildozer android debug

# 5. APK 다운로드
from google.colab import files
files.download('bin/*.apk')
```

**주의**: Colab 세션은 12시간 후 자동 종료됩니다.

---

## 방법 3: Docker Desktop (Windows)

**장점**: Windows에서 실행, 가상머신보다 가벼움

### 1단계: Docker Desktop 설치

1. https://www.docker.com/products/docker-desktop/ 다운로드
2. 설치 후 실행

### 2단계: Dockerfile 생성

프로젝트 폴더에 `Dockerfile` 생성:

```dockerfile
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    git zip unzip openjdk-17-jdk python3-pip \
    autoconf libtool pkg-config zlib1g-dev \
    libncurses5-dev libncursesw5-dev libtinfo5 \
    cmake libffi-dev libssl-dev

RUN pip3 install --user buildozer
ENV PATH=$PATH:/root/.local/bin

WORKDIR /app
COPY . .

CMD ["buildozer", "android", "debug"]
```

### 3단계: 빌드 실행

PowerShell에서:

```powershell
cd C:\Users\PC\Desktop\음성변환
docker build -t voicetotext .
docker run -v ${PWD}/bin:/app/bin voicetotext
```

---

## 방법 4: VirtualBox (무료 가상머신)

**장점**: 완전한 Linux 환경, 안정적

### 1단계: VirtualBox 설치

1. https://www.virtualbox.org/ 다운로드
2. 설치

### 2단계: Ubuntu ISO 다운로드

1. https://ubuntu.com/download/desktop 에서 Ubuntu 22.04 LTS 다운로드

### 3단계: 가상머신 생성 및 Ubuntu 설치

1. VirtualBox 실행
2. 새 가상머신 생성 (메모리 4GB 이상 권장)
3. Ubuntu ISO 마운트하여 설치
4. 설치 후 Ubuntu에서 빌드 진행

---

## 방법 5: 온라인 빌드 서비스 (유료)

- **Appetize.io**: 온라인 빌드 서비스
- **Bitrise**: CI/CD 플랫폼 (무료 플랜 있음)

---

## 추천 순서

1. **GitHub Actions** (가장 쉬움, 무료, 자동화)
2. **Google Colab** (브라우저만 있으면 됨)
3. **Docker Desktop** (Windows에서 실행 가능)
4. **VirtualBox** (완전한 Linux 환경)

---

## 빠른 테스트 (PC에서만)

APK 없이 PC에서 앱 테스트:

```powershell
pip install kivy pyjnius plyer
python main.py
```

**주의**: PC에서는 Android 음성 인식이 작동하지 않습니다. UI만 확인 가능합니다.

