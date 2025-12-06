# GitHub Actions로 APK 빌드하기 (가장 쉬운 방법)

## 단계별 가이드

### 1단계: GitHub 계정 및 저장소 생성

1. **GitHub 계정 만들기** (없으면)
   - https://github.com 접속
   - Sign up 클릭하여 계정 생성

2. **새 저장소 만들기**
   - GitHub 로그인 후 우측 상단 **+** → **New repository** 클릭
   - Repository name: `voicetotext` (원하는 이름)
   - **Public** 선택 (무료 사용 시)
   - **Create repository** 클릭

### 2단계: 프로젝트 파일 업로드

**방법 A: 웹에서 직접 업로드 (가장 쉬움)**

1. GitHub 저장소 페이지에서 **uploading an existing file** 클릭
2. 다음 파일들을 드래그 앤 드롭:
   - `main.py`
   - `buildozer.spec`
   - `requirements_android.txt`
   - `.github/workflows/build.yml` (이미 생성됨)
3. **Commit changes** 클릭

**방법 B: Git 명령어 사용 (선택사항)**

```powershell
# Git 설치 확인 (없으면 https://git-scm.com/ 에서 설치)
git --version

# 프로젝트 폴더에서
cd C:\Users\PC\Desktop\음성변환
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/사용자이름/voicetotext.git
git push -u origin main
```

### 3단계: APK 빌드 실행

1. GitHub 저장소 페이지에서 **Actions** 탭 클릭
2. 왼쪽 메뉴에서 **Build APK** 선택
3. **Run workflow** 버튼 클릭
4. **Run workflow** 다시 클릭하여 확인

### 4단계: 빌드 완료 대기

- 빌드는 약 **30분~1시간** 소요됩니다
- 진행 상황은 **Actions** 탭에서 실시간 확인 가능
- 노란색 점: 진행 중
- 초록색 체크: 성공
- 빨간색 X: 실패

### 5단계: APK 다운로드

1. 빌드 완료 후 (초록색 체크 표시)
2. **Build APK** 클릭
3. **Summary** 페이지에서 **Artifacts** 섹션 찾기
4. **app-debug** 클릭하여 다운로드
5. 압축 해제 후 `.apk` 파일을 안드로이드 폰에 설치

---

## 문제 해결

### "workflow_dispatch" 오류
- `.github/workflows/build.yml` 파일이 올바른 위치에 있는지 확인
- 파일 내용이 정확한지 확인

### 빌드 실패
- **Actions** 탭에서 빌드 로그 확인
- 빨간색 X 클릭하여 오류 메시지 확인
- `buildozer.spec` 파일 설정 확인

### APK 다운로드 안 됨
- 빌드가 완전히 완료될 때까지 대기
- 브라우저 새로고침
- 다른 브라우저에서 시도

---

## 자동 빌드 설정

코드를 수정하고 GitHub에 푸시하면 자동으로 빌드됩니다:

```powershell
git add .
git commit -m "코드 수정"
git push
```

---

## 추가 팁

- **빌드 시간 단축**: `buildozer.spec`에서 불필요한 아키텍처 제거
  ```ini
  android.archs = arm64-v8a  # 하나만 빌드하면 더 빠름
  ```

- **릴리즈 빌드**: 디버그 대신 릴리즈 빌드
  ```yaml
  buildozer android release
  ```

