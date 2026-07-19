# MovieMaker 🎬

[한국어](#한국어) | [English](#english)

---

<a name="한국어"></a>
## 🇰🇷 한국어 설명서

`moviemaker.py`는 MP3 음악 파일과 여러 장의 이미지(JPG, PNG, BMP, GIF)를 결합하여 화면에 꽉 차는 모바일 세로형 숏폼(Shorts, Reels, TikTok 등) 또는 다양한 해상도의 MP4 동영상을 자동으로 생성해 주는 파이썬 CLI 도구입니다.

### 주요 기능 ✨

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

### 요구 사항 📋

- **Python**: 3.8 이상 권장
- **FFmpeg**: 시스템에 설치되어 CLI 명령어로 실행 가능해야 함 (`ffmpeg`)

#### FFmpeg 설치 방법
- **Linux (Ubuntu/Debian)**: `sudo apt update && sudo apt install ffmpeg`
- **macOS**: `brew install ffmpeg`
- **Windows**: [FFmpeg 공식 홈페이지](https://ffmpeg.org/download.html) 또는 `winget install FFmpeg`

### 설치 방법 📦

필요한 파이썬 라이브러리를 설치합니다:

```bash
pip install -r requirements.txt
```

### 사용 방법 🚀

#### 1. 기본 동영상 생성
```bash
python moviemaker.py audio.mp3 image1.jpg image2.jpg image3.jpg -o output.mp4
```
옵션 플래그(`-a`, `-i`)를 사용하여 명시적으로 지정할 수도 있습니다:
```bash
python moviemaker.py -a background_music.mp3 -i image1.jpg image2.jpg -o shorts_video.mp4
```

#### 2. 미리보기 웹 페이지 생성 및 순서 편집 워크플로우 💡
```bash
# Step 1: 미리보기 HTML 생성
python moviemaker.py *.jpg --preview preview.html

# Step 2: preview.html을 브라우저로 연 뒤, 드래그 앤 드롭으로 순서 변경 후 [playlist.json 다운로드]

# Step 3: JSON 기반으로 최종 동영상 생성
python moviemaker.py -a background_music.mp3 --input-json playlist.json -o final_video.mp4
```

#### 3. 해상도 및 프레임 레이트 변경
```bash
# 가로형 비디오 (16:9, 1920x1080) 생성
python moviemaker.py -a audio.mp3 -i *.jpg --target-size 1920 1080 -o wide_video.mp4

# 60 FPS 비디오 생성
python moviemaker.py -a audio.mp3 -i *.jpg --fps 60 -o high_fps_video.mp4
```

### CLI 옵션 상세 안내 ⚙️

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

<a name="english"></a>
## 🇺🇸 English Documentation

`moviemaker.py` is a Python CLI tool designed to automatically assemble MP3 audio files and image files (JPG, PNG, BMP, GIF) into mobile-friendly vertical short-form videos (Shorts, Reels, TikTok) or videos with custom aspect ratios and resolutions.

### Key Features ✨

1. **Face Detection-Based Smart Crop**
   - Leverages OpenCV's Haar Cascade classifier to detect human faces automatically.
   - Smartly crops and resizes images around detected face regions to fit the target resolution (default: 1080x1920).
   - Falls back to center cropping if no face is detected.

2. **Automatic Audio Duration Sync**
   - Analyzes total MP3 audio duration and evenly distributes screen time for each provided image.

3. **Web-Based Interactive Preview**
   - Use `--preview` to generate an HTML page along with preprocessed crop assets in `preview_assets/`.
   - Open the page in a browser to filter, reorder, and organize images using an intuitive drag-and-drop interface, then download `playlist.json`.

4. **Fast JSON-Based Video Generation**
   - Pass `--input-json playlist.json` to skip smart-crop processing and quickly render the final video according to your saved playlist.

5. **Custom Resolution & FPS Settings**
   - Supports default 1080x1920 (vertical shorts) as well as horizontal formats (e.g., `--target-size 1920 1080` for 16:9) or custom frame rates (`--fps`).

### Requirements 📋

- **Python**: 3.8 or higher
- **FFmpeg**: System binary must be installed and accessible in system PATH (`ffmpeg`)

#### How to Install FFmpeg
- **Linux (Ubuntu/Debian)**: `sudo apt update && sudo apt install ffmpeg`
- **macOS**: `brew install ffmpeg`
- **Windows**: [FFmpeg Official Website](https://ffmpeg.org/download.html) or `winget install FFmpeg`

### Installation 📦

Install required Python dependencies:

```bash
pip install -r requirements.txt
```

### Usage 🚀

#### 1. Basic Video Generation
```bash
python moviemaker.py audio.mp3 image1.jpg image2.jpg image3.jpg -o output.mp4
```
Alternatively, use explicit option flags (`-a`, `-i`):
```bash
python moviemaker.py -a background_music.mp3 -i image1.jpg image2.jpg -o shorts_video.mp4
```

#### 2. Interactive Preview & Reorder Workflow 💡
```bash
# Step 1: Generate preview HTML page
python moviemaker.py *.jpg --preview preview.html

# Step 2: Open preview.html in browser, arrange images using drag & drop, and click [Save Order (Download playlist.json)]

# Step 3: Render final video using the saved JSON playlist
python moviemaker.py -a background_music.mp3 --input-json playlist.json -o final_video.mp4
```

#### 3. Custom Resolution & Frame Rate
```bash
# Generate 16:9 Landscape Video (1920x1080)
python moviemaker.py -a audio.mp3 -i *.jpg --target-size 1920 1080 -o wide_video.mp4

# Generate 60 FPS Video
python moviemaker.py -a audio.mp3 -i *.jpg --fps 60 -o high_fps_video.mp4
```

### CLI Options Reference ⚙️

| Option | Description | Default |
| --- | --- | --- |
| `files` | Positional arguments for MP3 audio and image file paths | `None` |
| `-a`, `--audio` | Path to background MP3 audio file | `None` |
| `-i`, `--images` | List of image paths (`.jpg`, `.png`, `.bmp`, `.gif`) | `None` |
| `-o`, `--output` | Output MP4 video file path | `shorts_music_video.mp4` |
| `--fps` | Video frame rate (FPS) | `24` |
| `--target-size` | Output video resolution (`WIDTH HEIGHT`) | `1080 1920` |
| `--preview` | Path to output preview HTML file (e.g., `preview.html`) | `None` |
| `--input-json` | Path to JSON file containing image sequence | `None` |

### Supported Formats 📁

- **Audio**: `.mp3`
- **Images**: `.jpg`, `.jpeg`, `.png`, `.bmp`, `.gif`
