# MovieMaker 🎬

`moviemaker.py`는 MP3 음악 파일과 여러 장의 이미지(JPG, PNG, BMP, GIF)를 결합하여 화면에 꽉 차는 모바일 세로형 숏폼(Shorts, Reels, TikTok 등) 또는 다양한 해상도의 MP4 동영상을 자동으로 생성해 주는 파이썬 CLI 도구입니다.

---

## 주요 기능 ✨

1. **얼굴 감지 기반 스마트 크롭 (Smart Crop)**
   - OpenCV의 Haar Cascade 알고리즘을 사용해 이미지 내 얼굴을 자동으로 감지합니다.
   - 인물(얼굴)이 있는 위치를 중심으로 타겟 해상도(기본 1080x1920) 비율에 맞춰 크롭 및 리사이즈합니다.
   - 얼굴이 감지되지 않는 경우 이미지의 중앙을 기준으로 크롭합니다.

2. **자동 음악 길이 동기화**
   - 입력한 MP3 음원의 전체 재생 시간을 분석하여, 제공된 이미지 수에 따라 각 이미지의 노출(전환) 시간을 자동으로 균등 배분합니다.

3. **웹 기반 미리보기 및 순서 편집 (Interactive Preview)**
   - `--preview` 옵션을 사용해 처리된 이미지들과 웹 편집용 HTML 페이지를 생성할 수 있습니다.
   - 브라우저에서 드래그 앤 드롭(Drag & Drop)으로 이미지 포함 여부 및 배치 순서를 직관적으로 지정한 후 `playlist.json` 파일로 저장할 수 있습니다.

4. **JSON 기반 빠른 영상 재생성**
   - 미리보기 편집을 통해 생성된 `playlist.json` 경로를 `--input-json` 옵션으로 전달하면, 스마트 크롭 재처리 없이 빠르게 최종 동영상을 생성할 수 있습니다.

5. **자유로운 해상도 및 FPS 설정**
   - 기본 1080x1920(세로형 쇼츠) 외에도 `--target-size 1920 1080`(가로형 16:9) 등 원하는 영상 크기를 자유롭게 지정할 수 있습니다.

---

## 요구 사항 📋

- **Python**: 3.8 이상 권장
- **FFmpeg**: 시스템에 설치되어 CLI 명령어로 실행 가능해야 함 (`ffmpeg`)

### FFmpeg 설치 방법
- **Linux (Ubuntu/Debian)**: `sudo apt update && sudo apt install ffmpeg`
- **macOS**: `brew install ffmpeg`
- **Windows**: [FFmpeg 공식 홈페이지](https://ffmpeg.org/download.html) 또는 `winget install FFmpeg`

---

## 설치 방법 📦

필요한 파이썬 라이브러리를 설치합니다:

```bash
pip install -r requirements.txt
```

#### `requirements.txt` 패키지 목록
- `ffmpeg-python`: FFmpeg 파이썬 바인딩
- `opencv-python-headless`: OpenCV 영상/이미지 처리 라이브러리
- `numpy`: 행렬 및 수치 계산 라이브러리

---

## 사용 방법 🚀

### 1. 기본 동영상 생성

MP3 파일과 이미지 파일들을 인자로 전달하여 바로 세로형 동영상을 제작합니다.

```bash
python moviemaker.py audio.mp3 image1.jpg image2.jpg image3.jpg -o output.mp4
```

옵션 플래그(`-a`, `-i`)를 사용하여 명시적으로 지정할 수도 있습니다:

```bash
python moviemaker.py -a background_music.mp3 -i image1.jpg image2.jpg -o shorts_video.mp4
```

---

### 2. 미리보기 웹 페이지 생성 및 순서 편집 워크플로우 💡

이미지 수가 많거나 원하는 순서대로 영상 클립을 배치하고 싶다면 미리보기 워크플로우를 권장합니다.

#### Step 1: HTML 미리보기 생성
```bash
python moviemaker.py *.jpg --preview preview.html
```
- `preview_assets/` 폴더에 스마트 크롭 처리된 이미지들이 저장되고, `preview.html` 파일이 생성됩니다.

#### Step 2: 웹 브라우저에서 편집
- 생성된 `preview.html` 파일을 웹 브라우저로 엽니다.
- **사용 가능한 이미지** 목록에서 **선택된 이미지** 영역으로 원하는 이미지들을 드래그 앤 드롭합니다.
- 선택된 이미지 영역 안에서 드래그하여 영상에 나타날 순서를 조정합니다.
- 하단의 **[순서 저장 (playlist.json 다운로드)]** 버튼을 클릭하여 `playlist.json` 파일을 다운로드(또는 작업 디렉토리에 저장)합니다.

#### Step 3: JSON 기반으로 최종 동영상 생성
```bash
python moviemaker.py -a background_music.mp3 --input-json playlist.json -o final_video.mp4
```

---

### 3. 해상도 및 프레임 레이트 변경

#### 가로형 비디오 (16:9, 1920x1080) 생성
```bash
python moviemaker.py -a audio.mp3 -i *.jpg --target-size 1920 1080 -o wide_video.mp4
```

#### 고프레임(60 FPS) 비디오 생성
```bash
python moviemaker.py -a audio.mp3 -i *.jpg --fps 60 -o high_fps_video.mp4
```

---

## CLI 옵션 상세 안내 ⚙️

| 옵션 | 설명 | 기본값 |
| --- | --- | --- |
| `files` | MP3 오디오 및 이미지 파일 경로 목록 (자동 분류됨) | `None` |
| `-a`, `--audio` | 배경 음악으로 사용할 MP3 오디오 파일 경로 | `None` |
| `-i`, `--images` | 비디오에 포함할 이미지 파일 경로 목록 (`.jpg`, `.png`, `.bmp`, `.gif`) | `None` |
| `-o`, `--output` | 생성될 최종 MP4 비디오 파일 경로 | `shorts_music_video.mp4` |
| `--fps` | 출력 비디오의 프레임 레이트 (FPS) | `24` |
| `--target-size` | 비디오 해상도 지정 (`WIDTH HEIGHT`) | `1080 1920` |
| `--preview` | 미리보기 HTML 웹 페이지 경로 (예: `preview.html`) | `None` |
| `--input-json` | 이미지 순서 정보가 포함된 JSON 파일 경로 | `None` |

---

## 지원 파일 형식 📁

- **오디오**: `.mp3`
- **이미지**: `.jpg`, `.jpeg`, `.png`, `.bmp`, `.gif`
