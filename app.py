from flask import Flask, render_template_string, request, jsonify
import os
from datetime import datetime
import logging

# --- 설정 ---
app = Flask(__name__)
PORT = 1100

# 데이터 저장 경로 (현재 파일 실행 위치 기준)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "saved_records")

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# --- HTML/JS/CSS 프론트엔드 코드 ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>🦻 소리 자막 변환기</title>
    <style>
        /* 모바일 최적화 스타일 */
        :root {
            --primary-color: #4CAF50;
            --bg-color: #f0f2f5;
            --card-bg: #ffffff;
        }
        body {
            font-family: 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
            margin: 0;
            padding: 0;
            background-color: var(--bg-color);
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        
        /* 상단 헤더 */
        header {
            background-color: var(--primary-color);
            color: white;
            padding: 15px;
            text-align: center;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            flex-shrink: 0;
        }
        header h1 { margin: 0; font-size: 1.2rem; }

        /* 메인 컨텐츠 (채팅 영역) */
        #chat-container {
            flex: 1;
            padding: 20px;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 15px;
        }
        
        /* 자막 박스 스타일 */
        .subtitle-box {
            background: var(--card-bg);
            padding: 15px;
            border-radius: 15px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            border-left: 5px solid var(--primary-color);
            word-break: break-word;
            animation: fadeIn 0.3s ease;
        }
        .time-stamp {
            font-size: 0.8rem;
            color: #888;
            margin-bottom: 5px;
            display: block;
        }
        .text-content {
            font-weight: bold;
            color: #333;
            line-height: 1.4;
        }

        /* 하단 컨트롤 패널 */
        .controls {
            background: white;
            padding: 15px;
            border-top: 1px solid #ddd;
            flex-shrink: 0;
        }
        
        /* 버튼 스타일 */
        .btn {
            border: none;
            padding: 12px;
            border-radius: 10px;
            font-size: 1rem;
            font-weight: bold;
            cursor: pointer;
            width: 100%;
            margin-bottom: 10px;
            transition: 0.2s;
        }
        .btn-record { background-color: var(--primary-color); color: white; }
        .btn-record.recording { background-color: #ff4444; animation: pulse 1.5s infinite; }
        .btn-save { background-color: #2196F3; color: white; }
        .btn-load { background-color: #FF9800; color: white; }
        
        /* 설정 패널 (슬라이더 등) */
        .settings-panel {
            background: #eee;
            padding: 10px;
            border-radius: 10px;
            margin-bottom: 10px;
        }
        .slider-container { display: flex; align-items: center; gap: 10px; }
        input[type=range] { flex: 1; }
        
        /* 파일명 입력 모달 등 */
        .input-group { display: flex; gap: 5px; margin-bottom: 10px; }
        input[type=text] {
            flex: 1; padding: 10px; border: 1px solid #ddd; border-radius: 5px;
        }

        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.7; } 100% { opacity: 1; } }
    </style>
</head>
<body>

<header>
    <h1>🦻 소리 자막 변환기</h1>
</header>

<div id="chat-container">
    <div class="subtitle-box" style="border-left-color: #ccc;">
        <span class="text-content" style="font-size: 20px;">마이크 버튼을 누르고 말씀하세요.</span>
    </div>
</div>

<div class="controls">
    <!-- 글자 크기 조절 -->
    <div class="settings-panel">
        <div class="slider-container">
            <span>가나다</span>
            <input type="range" id="fontSizeSlider" min="20" max="60" value="30">
            <span style="font-size: 1.5em; font-weight:bold;">가나다</span>
        </div>
    </div>

    <!-- 기능 버튼 -->
    <button id="recordBtn" class="btn btn-record">🎤 듣기 시작</button>
    
    <div style="display: flex; gap: 10px;">
        <button onclick="toggleSavePanel()" class="btn btn-save" style="margin:0;">💾 저장</button>
        <button onclick="fetchFileList()" class="btn btn-load" style="margin:0;">📂 불러오기</button>
    </div>
    
    <button onclick="clearMessages()" class="btn" style="background:#f44336; color:white; margin-top:5px;">🗑️ 대화 내용 초기화</button>

    <!-- 저장 패널 (숨김) -->
    <div id="savePanel" style="display:none; margin-top:10px;">
        <div class="input-group">
            <input type="text" id="filenameInput" placeholder="파일명을 입력하세요">
            <button onclick="saveData()" class="btn" style="width: auto; margin:0; background:#2196F3; color:white;">확인</button>
        </div>
    </div>

    <!-- 불러오기 패널 (숨김) -->
    <div id="loadPanel" style="display:none; margin-top:10px;">
        <select id="fileSelect" style="width:100%; padding:10px; margin-bottom:10px; border-radius:5px;">
            <option>파일 목록 로딩중...</option>
        </select>
        <button onclick="loadData()" class="btn" style="background:#FF9800; color:white;">불러오기 실행</button>
    </div>
</div>

<script>
    // --- 1. 변수 및 설정 ---
    const recordBtn = document.getElementById('recordBtn');
    const chatContainer = document.getElementById('chat-container');
    const fontSizeSlider = document.getElementById('fontSizeSlider');
    
    let isRecording = false;
    let recognition = null;
    let messages = [];
    const isMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent);

    // --- 2. 글자 크기 조절 ---
    fontSizeSlider.addEventListener('input', (e) => {
        const size = e.target.value;
        document.querySelectorAll('.text-content').forEach(el => {
            el.style.fontSize = size + 'px';
        });
    });

    // --- 3. 웹 음성 인식 초기화 ---
    let currentMessageDiv = null; // 현재 업데이트 중인 메시지 div
    
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true; // 중간 결과 활성화 (실시간 표시)
        recognition.lang = 'ko-KR';
        recognition.maxAlternatives = 1; // 빠른 반응을 위해 1개만 사용

        recognition.onresult = function(event) {
            let interimTranscript = '';
            let finalTranscript = '';
            
            // 모든 결과를 순회하면서 중간 결과와 최종 결과 분리
            for (let i = event.resultIndex; i < event.results.length; i++) {
                const result = event.results[i];
                const transcript = result[0].transcript;
                
                if (result.isFinal) {
                    finalTranscript += transcript;
                } else {
                    interimTranscript += transcript;
                }
            }
            
            // 최종 결과가 있으면 즉시 추가 (바로바로 표시)
            if (finalTranscript.trim().length > 0) {
                // 이전 중간 메시지 제거
                if (currentMessageDiv) {
                    currentMessageDiv.remove();
                    currentMessageDiv = null;
                }
                
                // 최종 결과를 바로 추가 (즉시 표시)
                addMessage(finalTranscript.trim());
            }
            
            // 중간 결과가 있으면 실시간 업데이트 (바로바로 표시)
            if (interimTranscript.trim().length > 0) {
                updateCurrentMessage(interimTranscript.trim());
            } else if (finalTranscript.trim().length > 0 && currentMessageDiv) {
                // 최종 결과만 있고 중간 결과가 없으면 중간 메시지 제거
                currentMessageDiv.remove();
                currentMessageDiv = null;
            }
        };

        recognition.onerror = function(event) {
            console.error('음성 인식 오류:', event.error);
            if (event.error === 'not-allowed') {
                if (isMobile) {
                    alert('마이크 권한이 필요합니다.\\n\\n1. 안드로이드 설정 > 앱 > Chrome > 권한 > 마이크 > 허용\\n2. 크롬 주소창 왼쪽 자물쇠 아이콘 > 사이트 설정 > 마이크 > 허용\\n3. 페이지 새로고침 후 다시 시도');
                } else {
                    alert('마이크 권한을 허용해주세요.');
                }
                stopRecording();
            } else if (event.error === 'no-speech') {
                // 정상적인 상황, 무시
            } else if (event.error === 'aborted') {
                // 사용자가 중단한 경우, 무시
            }
        };
        
        recognition.onend = function() {
            // 중간 메시지가 있으면 최종 메시지로 변환
            if (currentMessageDiv && isRecording) {
                const text = currentMessageDiv.querySelector('.text-content').textContent;
                if (text && text.trim().length > 0) {
                    addMessage(text.trim());
                }
                currentMessageDiv = null;
            }
            
            if (isRecording) {
                // 녹음 중이면 자동 재시작 (안드로이드에서는 더 긴 지연)
                const delay = isMobile ? 300 : 100;
                setTimeout(() => {
                    if (isRecording) {
                        try {
                            recognition.start();
                        } catch(e) {
                            console.error('자동 재시작 오류:', e);
                            // 권한 오류면 중단
                            if (e.name === 'NotAllowedError' || e.message && e.message.includes('permission')) {
                                stopRecording();
                                if (isMobile) {
                                    alert('마이크 권한이 필요합니다.\\n\\n크롬 주소창 왼쪽 자물쇠 아이콘 > 사이트 설정 > 마이크 > 허용');
                                }
                            } else {
                                // 다른 오류는 한 번 더 시도
                                setTimeout(() => {
                                    if (isRecording) {
                                        try {
                                            recognition.start();
                                        } catch(e2) {
                                            stopRecording();
                                        }
                                    }
                                }, 500);
                            }
                        }
                    }
                }, delay);
            }
        };
    } else {
        alert("이 브라우저는 음성 인식을 지원하지 않습니다.");
    }

    // --- 4. 버튼 이벤트 ---
    recordBtn.addEventListener('click', function() {
        if (!isRecording) {
            startRecording();
        } else {
            stopRecording();
        }
    });

    function startRecording() {
        if (!recognition) {
            alert('음성 인식을 지원하지 않는 브라우저입니다.');
            return;
        }
        
        if (isRecording) {
            return;
        }
        
        // 녹음 시작 시 초기화
        currentMessageDiv = null;
        
        isRecording = true;
        recordBtn.textContent = "⏹️ 듣기 중단";
        recordBtn.classList.add('recording');
        
        try {
            recognition.start();
        } catch (error) {
            console.error('녹음 시작 오류:', error);
            isRecording = false;
            recordBtn.textContent = "🎤 듣기 시작";
            recordBtn.classList.remove('recording');
            
            if (isMobile) {
                alert('녹음을 시작할 수 없습니다.\\n\\n1. 안드로이드 설정 > 앱 > Chrome > 권한 > 마이크 > 허용\\n2. 크롬 주소창 왼쪽 자물쇠 아이콘 > 사이트 설정 > 마이크 > 허용\\n3. 페이지 새로고침');
            } else {
                alert('녹음을 시작할 수 없습니다. 마이크 권한을 확인해주세요.\\n\\n브라우저 주소창 왼쪽의 자물쇠 아이콘을 클릭하여 마이크 권한을 허용해주세요.');
            }
        }
    }

    function stopRecording() {
        isRecording = false;
        
        // 중간 메시지가 있으면 제거
        if (currentMessageDiv) {
            currentMessageDiv.remove();
            currentMessageDiv = null;
        }
        
        if (recognition) {
            recognition.stop();
        }
        recordBtn.textContent = "🎤 듣기 시작";
        recordBtn.classList.remove('recording');
    }

    function addMessage(text) {
        // 중간 메시지가 있으면 제거
        if (currentMessageDiv) {
            currentMessageDiv.remove();
            currentMessageDiv = null;
        }
        
        const now = new Date();
        const timeStr = now.getHours().toString().padStart(2,'0') + ":" + now.getMinutes().toString().padStart(2,'0');
        
        const div = document.createElement('div');
        div.className = 'subtitle-box';
        const currentSize = fontSizeSlider.value;
        div.innerHTML = `<span class="time-stamp">${timeStr}</span><span class="text-content" style="font-size: ${currentSize}px;">${text}</span>`;
        
        chatContainer.appendChild(div);
        chatContainer.scrollTop = chatContainer.scrollHeight;
        
        messages.push(`[${timeStr}] ${text}`);
    }
    
    function updateCurrentMessage(text) {
        const now = new Date();
        const timeStr = now.getHours().toString().padStart(2,'0') + ":" + now.getMinutes().toString().padStart(2,'0');
        const currentSize = fontSizeSlider.value;
        
        // 기존 중간 메시지가 없으면 새로 생성
        if (!currentMessageDiv) {
            currentMessageDiv = document.createElement('div');
            currentMessageDiv.className = 'subtitle-box';
            currentMessageDiv.style.opacity = '0.7'; // 중간 결과는 약간 투명하게
            chatContainer.appendChild(currentMessageDiv);
        }
        
        // 메시지 내용 실시간 업데이트
        currentMessageDiv.innerHTML = `<span class="time-stamp">${timeStr}</span><span class="text-content" style="font-size: ${currentSize}px;">${text}</span>`;
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }
    
    function clearMessages() {
        if (confirm('모든 대화 내용을 삭제하시겠습니까?')) {
            chatContainer.innerHTML = "";
            messages = [];
            
            const defaultDiv = document.createElement('div');
            defaultDiv.className = 'subtitle-box';
            defaultDiv.style.borderLeftColor = '#ccc';
            const currentSize = fontSizeSlider.value;
            defaultDiv.innerHTML = `<span class="text-content" style="font-size: ${currentSize}px;">마이크 버튼을 누르고 말씀하세요.</span>`;
            chatContainer.appendChild(defaultDiv);
        }
    }

    // --- 5. 저장/불러오기 (서버 통신) ---
    function toggleSavePanel() {
        document.getElementById('savePanel').style.display = 
            document.getElementById('savePanel').style.display === 'none' ? 'block' : 'none';
        document.getElementById('loadPanel').style.display = 'none';
        
        // 기본 파일명 설정
        const now = new Date();
        const defaultName = now.getFullYear() + 
            (now.getMonth()+1).toString().padStart(2,'0') + 
            now.getDate().toString().padStart(2,'0') + "_" +
            now.getHours().toString().padStart(2,'0') + 
            now.getMinutes().toString().padStart(2,'0');
        document.getElementById('filenameInput').value = defaultName;
    }

    function saveData() {
        const filename = document.getElementById('filenameInput').value;
        if (!filename) { alert("파일명을 입력하세요."); return; }
        if (messages.length === 0) { alert("저장할 대화 내용이 없습니다."); return; }

        fetch('/save', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ filename: filename, content: messages.join("\\n") })
        })
        .then(res => res.json())
        .then(data => {
            if(data.success) {
                alert("저장되었습니다! (" + data.path + ")");
                document.getElementById('savePanel').style.display = 'none';
                
                // 모든 내용 초기화
                chatContainer.innerHTML = "";
                messages = [];
                
                // 기본 메시지 추가
                const defaultDiv = document.createElement('div');
                defaultDiv.className = 'subtitle-box';
                defaultDiv.style.borderLeftColor = '#ccc';
                const currentSize = fontSizeSlider.value;
                defaultDiv.innerHTML = `<span class="text-content" style="font-size: ${currentSize}px;">마이크 버튼을 누르고 말씀하세요.</span>`;
                chatContainer.appendChild(defaultDiv);
            } else {
                alert("오류: " + data.message);
            }
        });
    }

    function fetchFileList() {
        document.getElementById('loadPanel').style.display = 
            document.getElementById('loadPanel').style.display === 'none' ? 'block' : 'none';
        document.getElementById('savePanel').style.display = 'none';

        fetch('/list')
        .then(res => res.json())
        .then(files => {
            const select = document.getElementById('fileSelect');
            select.innerHTML = "";
            if (files.length === 0) {
                select.innerHTML = "<option>저장된 파일 없음</option>";
                return;
            }
            files.forEach(f => {
                const option = document.createElement('option');
                option.value = f;
                // 날짜/파일명 형식을 보기 좋게 표시 (예: 2025-12-06/파일명.txt)
                option.text = f;
                select.appendChild(option);
            });
        });
    }

    function loadData() {
        const filename = document.getElementById('fileSelect').value;
        if (!filename || filename === "저장된 파일 없음") return;

        fetch('/load?filename=' + encodeURIComponent(filename))
        .then(res => res.json())
        .then(data => {
            if(data.success) {
                // 화면 초기화 및 내용 로드
                chatContainer.innerHTML = "";
                messages = []; // 기존 메모리 초기화
                
                const lines = data.content.split("\\n");
                lines.forEach(line => {
                    // [시간] 내용 형식 파싱 (단순화)
                    let text = line;
                    let time = "";
                    if (line.startsWith("[")) {
                        const endIdx = line.indexOf("]");
                        if (endIdx > -1) {
                            time = line.substring(1, endIdx);
                            text = line.substring(endIdx + 1).trim();
                        }
                    }
                    
                    const div = document.createElement('div');
                    div.className = 'subtitle-box';
                    const currentSize = fontSizeSlider.value;
                    div.innerHTML = `<span class="time-stamp">${time}</span><span class="text-content" style="font-size: ${currentSize}px;">${text}</span>`;
                    chatContainer.appendChild(div);
                    messages.push(line);
                });
                alert("불러오기 완료!");
                document.getElementById('loadPanel').style.display = 'none';
            } else {
                alert("오류: " + data.message);
            }
        });
    }
</script>
</body>
</html>
"""

# --- Flask 라우트 ---

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/save', methods=['POST'])
def save_file():
    try:
        data = request.json
        filename = data.get('filename', 'untitled')
        content = data.get('content', '')
        
        # 확장자 처리
        if not filename.endswith('.txt'):
            filename += '.txt'
        
        # 오늘 날짜 폴더 생성 (YYYY-MM-DD 형식)
        today = datetime.now().strftime('%Y-%m-%d')
        date_dir = os.path.join(DATA_DIR, today)
        if not os.path.exists(date_dir):
            os.makedirs(date_dir)
            
        filepath = os.path.join(date_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
            
        return jsonify({'success': True, 'path': f'{today}/{filename}'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/list', methods=['GET'])
def list_files():
    try:
        files = []
        # 모든 날짜 폴더를 순회하며 파일 찾기
        if os.path.exists(DATA_DIR):
            for date_folder in os.listdir(DATA_DIR):
                date_path = os.path.join(DATA_DIR, date_folder)
                if os.path.isdir(date_path):
                    for filename in os.listdir(date_path):
                        if filename.endswith('.txt'):
                            # 날짜/파일명 형식으로 저장
                            files.append(f'{date_folder}/{filename}')
        
        files.sort(reverse=True) # 최신순
        return jsonify(files)
    except Exception as e:
        return jsonify([])

@app.route('/load', methods=['GET'])
def load_file():
    try:
        filename = request.args.get('filename')
        # filename 형식: "YYYY-MM-DD/파일명.txt"
        filepath = os.path.join(DATA_DIR, filename)
        
        if not os.path.exists(filepath):
            return jsonify({'success': False, 'message': '파일을 찾을 수 없습니다.'})
            
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        return jsonify({'success': True, 'content': content})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


if __name__ == '__main__':
    import socket
    # 로컬 IP 주소 가져오기
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    http_url = f"http://{local_ip}:{PORT}"
    
    print(f"\n{'='*60}")
    print(f"🚀 서버가 시작되었습니다!")
    print(f"📡 HTTP 주소: {http_url}")
    print(f"💡 localhost 주소: http://localhost:{PORT}")
    print(f"💡 HTTP로 접속해도 마이크 권한을 사용할 수 있습니다!")
    print(f"💡 브라우저 주소창 왼쪽의 자물쇠 아이콘을 클릭하여 마이크 권한을 허용하세요.")
    print(f"{'='*60}\n")
    
    # 0.0.0.0으로 설정하여 외부 접속 허용
    app.run(host='0.0.0.0', port=PORT, debug=True)