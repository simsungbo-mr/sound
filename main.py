"""
청각장애인용 음성-텍스트 변환 앱
Kivy 기반으로 APK 변환 가능
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.slider import Slider
from kivy.clock import Clock
from kivy.utils import platform
from kivy.logger import Logger
import os
import json
from datetime import datetime
# Android 관련 import
ANDROID_SPEECH_AVAILABLE = False
PythonActivity = None
SpeechRecognizer = None
RecognitionListener = None

if platform == 'android':
    try:
        from jnius import autoclass, PythonJavaClass, java_method
        from plyer import storagepath
        from plyer.utils import platform as plyer_platform
        
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        SpeechRecognizer = autoclass('android.speech.SpeechRecognizer')
        RecognitionListener = autoclass('android.speech.RecognitionListener')
        ANDROID_SPEECH_AVAILABLE = True
    except Exception as e:
        Logger.warning(f'Android Speech Recognition not available: {e}')
        ANDROID_SPEECH_AVAILABLE = False

# 데이터 저장 경로는 앱 초기화 시 설정
BASE_DIR = None
DATA_DIR = None

def get_base_dir():
    """저장 경로 가져오기"""
    global BASE_DIR
    if BASE_DIR:
        return BASE_DIR
    
    if platform == 'android':
        try:
            from jnius import autoclass
            Environment = autoclass('android.os.Environment')
            if PythonActivity:
                ext_storage = Environment.getExternalStorageDirectory()
                BASE_DIR = os.path.join(str(ext_storage.toString()), 'VoiceToText')
            else:
                BASE_DIR = os.path.join(os.path.expanduser('~'), 'VoiceToText')
        except:
            BASE_DIR = os.path.join(os.path.expanduser('~'), 'VoiceToText')
    else:
        BASE_DIR = os.path.join(os.path.expanduser('~'), 'VoiceToText')
    
    if not os.path.exists(BASE_DIR):
        os.makedirs(BASE_DIR)
    
    return BASE_DIR

def get_data_dir():
    """데이터 저장 디렉토리 가져오기"""
    global DATA_DIR
    if DATA_DIR:
        return DATA_DIR
    
    base = get_base_dir()
    DATA_DIR = os.path.join(base, 'saved_records')
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    return DATA_DIR


# Speech Recognition Listener 클래스
SpeechRecognitionListener = None
if platform == 'android' and ANDROID_SPEECH_AVAILABLE:
    try:
        from jnius import PythonJavaClass, java_method
        
        class SpeechRecognitionListener(PythonJavaClass):
            """Android 음성 인식 리스너"""
            __javainterfaces__ = ['android/speech/RecognitionListener']
            
            def __init__(self, callback):
                super().__init__()
                self.callback = callback
            
            @java_method('(Landroid/os/Bundle;)V')
            def onReadyForSpeech(self, params):
                Logger.info('Speech: Ready for speech')
            
            @java_method('()V')
            def onBeginningOfSpeech(self):
                Logger.info('Speech: Beginning of speech')
            
            @java_method('(F)V')
            def onRmsChanged(self, rmsdB):
                pass
            
            @java_method('([B)V')
            def onBufferReceived(self, buffer):
                pass
            
            @java_method('(Landroid/os/Bundle;)V')
            def onResults(self, results):
                try:
                    matches = results.getStringArrayList('results_recognition')
                    if matches and self.callback:
                        text = matches[0] if matches.size() > 0 else ''
                        if text:
                            self.callback(text)
                except Exception as e:
                    Logger.error(f'Speech: Error in onResults: {e}')
            
            @java_method('(Landroid/os/Bundle;)V')
            def onPartialResults(self, partialResults):
                try:
                    matches = partialResults.getStringArrayList('results_recognition')
                    if matches and self.callback:
                        text = matches[0] if matches.size() > 0 else ''
                        if text:
                            self.callback(text, is_partial=True)
                except Exception as e:
                    Logger.error(f'Speech: Error in onPartialResults: {e}')
            
            @java_method('(I)V')
            def onError(self, error):
                Logger.error(f'Speech: Error {error}')
                if self.callback:
                    self.callback(None, error=error)
            
            @java_method('()V')
            def onEndOfSpeech(self):
                Logger.info('Speech: End of speech')
    except Exception as e:
        Logger.error(f'Failed to create SpeechRecognitionListener: {e}')


class VoiceToTextApp(App):
    def build(self):
        # 마이크 권한 요청
        if platform == 'android':
            try:
                from android.permissions import request_permissions, Permission
                request_permissions([Permission.RECORD_AUDIO])
            except:
                pass
        
        # 메인 레이아웃
        main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # 헤더
        header = Label(
            text='🦻 음성-텍스트 변환기',
            size_hint_y=None,
            height=60,
            font_size=24,
            bold=True
        )
        main_layout.add_widget(header)
        
        # 글자 크기 조절 슬라이더
        size_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        size_label = Label(text='글자 크기:', size_hint_x=0.3)
        self.font_size_slider = Slider(min=20, max=60, value=30, step=1)
        self.font_size_label = Label(text='30px', size_hint_x=0.2)
        self.font_size_slider.bind(value=self.on_font_size_change)
        size_layout.add_widget(size_label)
        size_layout.add_widget(self.font_size_slider)
        size_layout.add_widget(self.font_size_label)
        main_layout.add_widget(size_layout)
        
        # 스크롤 가능한 텍스트 영역
        scroll = ScrollView()
        self.text_container = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None)
        self.text_container.bind(minimum_height=self.text_container.setter('height'))
        scroll.add_widget(self.text_container)
        main_layout.add_widget(scroll)
        
        # 초기 메시지
        self.add_message('마이크 버튼을 누르고 말씀하세요.', is_system=True)
        
        # 버튼 영역
        button_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=200, spacing=10)
        
        # 녹음 버튼
        self.record_btn = Button(
            text='🎤 듣기 시작',
            size_hint_y=None,
            height=50,
            background_color=(0.3, 0.7, 0.3, 1)
        )
        self.record_btn.bind(on_press=self.toggle_recording)
        button_layout.add_widget(self.record_btn)
        
        # 저장/불러오기 버튼
        save_load_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        save_btn = Button(text='💾 저장', background_color=(0.2, 0.6, 1, 1))
        save_btn.bind(on_press=self.show_save_dialog)
        load_btn = Button(text='📂 불러오기', background_color=(1, 0.6, 0, 1))
        load_btn.bind(on_press=self.show_load_dialog)
        save_load_layout.add_widget(save_btn)
        save_load_layout.add_widget(load_btn)
        button_layout.add_widget(save_load_layout)
        
        # 초기화 버튼
        clear_btn = Button(
            text='🗑️ 초기화',
            size_hint_y=None,
            height=50,
            background_color=(0.9, 0.3, 0.3, 1)
        )
        clear_btn.bind(on_press=self.clear_messages)
        button_layout.add_widget(clear_btn)
        
        main_layout.add_widget(button_layout)
        
        # 음성 인식 초기화
        self.is_recording = False
        self.speech_recognizer = None
        self.messages = []
        self.current_font_size = 30
        self.current_message_widget = None  # 실시간 업데이트용 위젯
        self.sentence_buffer = []  # 문장 버퍼 (줄바꿈 지연용)
        self.last_result_time = None  # 마지막 결과 시간
        self.buffer_timer = None  # 버퍼 타이머
        
        if platform == 'android' and ANDROID_SPEECH_AVAILABLE and SpeechRecognitionListener:
            try:
                activity = PythonActivity.mActivity
                self.speech_recognizer = SpeechRecognizer.createSpeechRecognizer(activity)
                self.listener = SpeechRecognitionListener(self.on_speech_result)
                self.speech_recognizer.setRecognitionListener(self.listener)
            except Exception as e:
                Logger.error(f'Failed to initialize speech recognizer: {e}')
        
        return main_layout
    
    def on_font_size_change(self, instance, value):
        self.current_font_size = int(value)
        self.font_size_label.text = f'{int(value)}px'
        # 기존 메시지들의 글자 크기 업데이트
        for widget in self.text_container.children:
            if hasattr(widget, 'text') and hasattr(widget, 'font_size'):
                widget.font_size = self.current_font_size
    
    def add_message(self, text, is_system=False):
        now = datetime.now()
        time_str = now.strftime('%H:%M')
        
        msg_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=10)
        
        time_label = Label(
            text=time_str,
            size_hint_x=0.2,
            font_size=12,
            color=(0.5, 0.5, 0.5, 1)
        )
        
        text_label = Label(
            text=text,
            size_hint_x=0.8,
            text_size=(None, None),
            halign='left',
            valign='middle',
            font_size=self.current_font_size,
            color=(0, 0, 0, 1) if not is_system else (0.5, 0.5, 0.5, 1)
        )
        text_label.bind(texture_size=text_label.setter('size'))
        
        msg_layout.add_widget(time_label)
        msg_layout.add_widget(text_label)
        
        self.text_container.add_widget(msg_layout)
        self.text_container.height = sum(child.height + 10 for child in self.text_container.children)
        
        if not is_system:
            self.messages.append(f'[{time_str}] {text}')
    
    def flush_buffer(self, dt=None):
        """버퍼에 쌓인 문장들을 한 번에 출력"""
        if not self.sentence_buffer:
            return
        
        # 버퍼의 모든 문장을 합치기
        combined_text = ' '.join(self.sentence_buffer)
        self.sentence_buffer = []
        
        # 최종 메시지로 추가
        if self.current_message_widget:
            # 중간 결과 위젯을 최종 결과로 변환
            self.current_message_widget.children[1].text = combined_text
            self.current_message_widget.children[1].color = (0, 0, 0, 1)  # 검은색으로 변경
            self.messages.append(f'[{datetime.now().strftime("%H:%M")}] {combined_text}')
            self.current_message_widget = None
        else:
            # 새 메시지 추가
            self.add_message(combined_text)
    
    def should_flush_buffer(self, text):
        """버퍼를 비워야 하는지 판단"""
        # 구두점이 있으면 줄바꿈
        if any(punct in text for punct in ['.', '!', '?', '。', '！', '？']):
            return True
        
        # 문장이 일정 길이 이상이면 줄바꿈 (30자 이상)
        if len(text) >= 30:
            return True
        
        # 버퍼에 쌓인 문장이 3개 이상이면 줄바꿈
        if len(self.sentence_buffer) >= 3:
            return True
        
        return False
    
    def on_speech_result(self, text, is_partial=False, error=None):
        if error:
            Logger.error(f'Speech recognition error: {error}')
            if error == 9:  # ERROR_INSUFFICIENT_PERMISSIONS
                self.show_popup('마이크 권한이 필요합니다.\n앱 설정에서 마이크 권한을 허용해주세요.')
            return
        
        if text:
            if is_partial:
                # 중간 결과는 실시간으로 업데이트
                # 버퍼의 내용과 합쳐서 표시
                display_text = ' '.join(self.sentence_buffer + [text]) if self.sentence_buffer else text
                
                if self.current_message_widget:
                    # 기존 위젯 업데이트
                    self.current_message_widget.children[1].text = display_text
                else:
                    # 새 위젯 생성
                    now = datetime.now()
                    time_str = now.strftime('%H:%M')
                    
                    msg_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=10)
                    
                    time_label = Label(
                        text=time_str,
                        size_hint_x=0.2,
                        font_size=12,
                        color=(0.5, 0.5, 0.5, 1)
                    )
                    
                    text_label = Label(
                        text=display_text,
                        size_hint_x=0.8,
                        text_size=(None, None),
                        halign='left',
                        valign='middle',
                        font_size=self.current_font_size,
                        color=(0.6, 0.6, 0.6, 1)  # 중간 결과는 회색
                    )
                    text_label.bind(texture_size=text_label.setter('size'))
                    
                    msg_layout.add_widget(time_label)
                    msg_layout.add_widget(text_label)
                    
                    # 맨 위에 추가
                    self.text_container.add_widget(msg_layout, len(self.text_container.children))
                    self.current_message_widget = msg_layout
                    self.text_container.height = sum(child.height + 10 for child in self.text_container.children)
            else:
                # 최종 결과를 버퍼에 추가
                self.sentence_buffer.append(text)
                self.last_result_time = datetime.now()
                
                # 기존 타이머 취소
                if self.buffer_timer:
                    Clock.unschedule(self.buffer_timer)
                
                # 버퍼를 비워야 하는지 확인
                if self.should_flush_buffer(text):
                    # 즉시 버퍼 비우기
                    self.flush_buffer()
                else:
                    # 2초 후 자동으로 버퍼 비우기 (새 결과가 없으면)
                    self.buffer_timer = Clock.schedule_once(self.flush_buffer, 2.0)
                
                # 자동 재시작
                if self.is_recording:
                    Clock.schedule_once(lambda dt: self.start_recording(), 0.3)
    
    def toggle_recording(self, instance):
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
    
    def start_recording(self):
        if platform != 'android' or not ANDROID_SPEECH_AVAILABLE:
            self.show_popup('안드로이드 기기에서만 음성 인식이 가능합니다.')
            return
        
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            RecognizerIntent = autoclass('android.speech.RecognizerIntent')
            activity = PythonActivity.mActivity
            
            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, 'ko-KR')
            intent.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, True)
            intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
            
            self.speech_recognizer.startListening(intent)
            self.is_recording = True
            self.record_btn.text = '⏹️ 듣기 중단'
            self.record_btn.background_color = (0.9, 0.3, 0.3, 1)
        except Exception as e:
            Logger.error(f'Failed to start recording: {e}')
            self.show_popup(f'녹음 시작 실패: {str(e)}')
    
    def stop_recording(self):
        if self.speech_recognizer:
            try:
                self.speech_recognizer.stopListening()
            except:
                pass
        self.is_recording = False
        self.record_btn.text = '🎤 듣기 시작'
        self.record_btn.background_color = (0.3, 0.7, 0.3, 1)
        
        # 버퍼에 남은 내용 처리
        if self.buffer_timer:
            Clock.unschedule(self.buffer_timer)
        self.flush_buffer()
        
        # 중간 결과 위젯 정리
        self.current_message_widget = None
    
    def clear_messages(self, instance):
        popup = Popup(
            title='초기화 확인',
            content=Label(text='모든 대화 내용을 삭제하시겠습니까?'),
            size_hint=(0.8, 0.3)
        )
        
        btn_layout = BoxLayout(orientation='horizontal', spacing=10)
        yes_btn = Button(text='예')
        yes_btn.bind(on_press=lambda x: (self.do_clear(), popup.dismiss()))
        no_btn = Button(text='아니오')
        no_btn.bind(on_press=popup.dismiss)
        btn_layout.add_widget(yes_btn)
        btn_layout.add_widget(no_btn)
        
        popup.content = BoxLayout(orientation='vertical')
        popup.content.add_widget(Label(text='모든 대화 내용을 삭제하시겠습니까?'))
        popup.content.add_widget(btn_layout)
        popup.open()
    
    def do_clear(self):
        self.text_container.clear_widgets()
        self.messages = []
        self.add_message('마이크 버튼을 누르고 말씀하세요.', is_system=True)
    
    def show_save_dialog(self, instance):
        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        
        filename_input = TextInput(
            text=datetime.now().strftime('%Y%m%d_%H%M'),
            multiline=False,
            size_hint_y=None,
            height=40
        )
        content.add_widget(Label(text='파일명:'))
        content.add_widget(filename_input)
        
        btn_layout = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=40)
        save_btn = Button(text='저장')
        cancel_btn = Button(text='취소')
        
        popup = Popup(
            title='파일 저장',
            content=content,
            size_hint=(0.8, 0.4)
        )
        
        def do_save(btn):
            filename = filename_input.text.strip()
            if not filename:
                filename = datetime.now().strftime('%Y%m%d_%H%M')
            self.save_file(filename)
            popup.dismiss()
        
        save_btn.bind(on_press=do_save)
        cancel_btn.bind(on_press=popup.dismiss)
        
        btn_layout.add_widget(save_btn)
        btn_layout.add_widget(cancel_btn)
        content.add_widget(btn_layout)
        
        popup.open()
    
    def save_file(self, filename):
        if not self.messages:
            self.show_popup('저장할 내용이 없습니다.')
            return
        
        # 날짜별 폴더 생성
        data_dir = get_data_dir()
        today = datetime.now().strftime('%Y-%m-%d')
        date_dir = os.path.join(data_dir, today)
        if not os.path.exists(date_dir):
            os.makedirs(date_dir)
        
        if not filename.endswith('.txt'):
            filename += '.txt'
        
        filepath = os.path.join(date_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.messages))
            self.show_popup(f'저장되었습니다!\n{filepath}')
            # 저장 후 초기화
            self.do_clear()
        except Exception as e:
            self.show_popup(f'저장 실패: {str(e)}')
    
    def show_load_dialog(self, instance):
        # 파일 목록 가져오기
        data_dir = get_data_dir()
        files = []
        if os.path.exists(data_dir):
            for date_folder in os.listdir(data_dir):
                date_path = os.path.join(data_dir, date_folder)
                if os.path.isdir(date_path):
                    for f in os.listdir(date_path):
                        if f.endswith('.txt'):
                            files.append(f'{date_folder}/{f}')
        
        if not files:
            self.show_popup('저장된 파일이 없습니다.')
            return
        
        files.sort(reverse=True)
        
        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        content.add_widget(Label(text='불러올 파일 선택:', size_hint_y=None, height=40))
        
        # 스크롤 가능한 파일 목록
        scroll = ScrollView()
        file_list = BoxLayout(orientation='vertical', spacing=5, size_hint_y=None)
        file_list.bind(minimum_height=file_list.setter('height'))
        
        self.selected_file = None
        
        for f in files:
            btn = Button(
                text=f,
                size_hint_y=None,
                height=50,
                background_color=(0.8, 0.8, 0.8, 1)
            )
            def make_callback(filename):
                def on_press(btn):
                    self.selected_file = filename
                    # 선택된 버튼 강조
                    for child in file_list.children:
                        child.background_color = (0.8, 0.8, 0.8, 1)
                    btn.background_color = (0.3, 0.7, 0.3, 1)
                return on_press
            btn.bind(on_press=make_callback(f))
            file_list.add_widget(btn)
        
        scroll.add_widget(file_list)
        content.add_widget(scroll)
        
        btn_layout = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=40)
        load_btn = Button(text='불러오기')
        cancel_btn = Button(text='취소')
        
        popup = Popup(
            title='파일 불러오기',
            content=content,
            size_hint=(0.9, 0.7)
        )
        
        def do_load(btn):
            if self.selected_file:
                self.load_file(self.selected_file)
                popup.dismiss()
            else:
                self.show_popup('파일을 선택해주세요.')
        
        load_btn.bind(on_press=do_load)
        cancel_btn.bind(on_press=popup.dismiss)
        
        btn_layout.add_widget(load_btn)
        btn_layout.add_widget(cancel_btn)
        content.add_widget(btn_layout)
        
        popup.open()
    
    def load_file(self, filename):
        data_dir = get_data_dir()
        filepath = os.path.join(data_dir, filename)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            self.text_container.clear_widgets()
            self.messages = []
            
            for line in content.split('\n'):
                if line.strip():
                    if line.startswith('['):
                        end_idx = line.find(']')
                        if end_idx > -1:
                            text = line[end_idx + 1:].strip()
                            if text:
                                self.add_message(text)
                    else:
                        if line.strip():
                            self.add_message(line.strip())
            
            self.show_popup('불러오기 완료!')
        except Exception as e:
            self.show_popup(f'불러오기 실패: {str(e)}')
    
    def show_popup(self, message):
        popup = Popup(
            title='알림',
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )
        popup.open()
        Clock.schedule_once(lambda dt: popup.dismiss(), 2)


if __name__ == '__main__':
    VoiceToTextApp().run()

