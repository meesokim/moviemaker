import argparse
import random
import re
from pathlib import Path
import os
import tempfile
import shutil
import ffmpeg
import json
import cv2
import numpy as np

SUPPORTED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".gif"}
SUPPORTED_AUDIO_EXTS = {".mp3"}

def smart_crop(image_path, output_path, target_size=(1080, 1920)):
    """
    이미지에서 얼굴을 감지하여 지정된 target_size에 맞게 스마트하게 크롭하고 리사이즈합니다.
    얼굴이 감지되면 얼굴을 중심으로 크롭 영역을 설정하고, 감지 실패 시 중앙을 기준으로 크롭합니다.
    """
    # 1. 이미지 로드
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"❌ 이미지를 불러올 수 없습니다: {image_path}")

    h, w, _ = img.shape
    target_w, target_h = target_size
    target_aspect = target_w / target_h

    # 2. 얼굴 검출
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(100, 100))

    poi_x, poi_y = w / 2, h / 2  # 기본 관심 지점: 이미지 중앙

    if len(faces) > 0:
        faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
        fx, fy, fw, fh = faces[0]
        poi_x = fx + fw / 2
        poi_y = fy + fh / 2
        print(f"ℹ️ '{Path(image_path).name}'에서 얼굴을 감지했습니다.")
    else:
        print(f"⚠️ '{Path(image_path).name}'에서 얼굴을 찾지 못해 중앙을 기준으로 크롭합니다.")

    # 3. 크롭 영역 계산
    img_aspect = w / h

    if img_aspect > target_aspect:  # 이미지가 타겟보다 넓은 경우
        crop_h = h
        crop_w = int(crop_h * target_aspect)
        y1, y2 = 0, h
        x1 = int(poi_x - crop_w / 2)
        # 경계 처리
        if x1 < 0: x1 = 0
        if x1 + crop_w > w: x1 = w - crop_w
        x2 = x1 + crop_w
    else:  # 이미지가 타겟보다 키가 큰 경우
        crop_w = w
        crop_h = int(crop_w / target_aspect)
        x1, x2 = 0, w
        y1 = int(poi_y - crop_h / 2)
        # 경계 처리
        if y1 < 0: y1 = 0
        if y1 + crop_h > h: y1 = h - crop_h
        y2 = y1 + crop_h

    # 4. 크롭 및 리사이즈
    cropped_img = img[y1:y2, x1:x2]
    resized_img = cv2.resize(cropped_img, target_size, interpolation=cv2.INTER_AREA)

    # 5. 결과 저장
    cv2.imwrite(output_path, resized_img)

def generate_preview_page(image_paths, html_output_path, target_size):
    """
    처리된 이미지들을 보여주고, 순서를 편집하여 JSON으로 저장할 수 있는
    HTML 미리보기 페이지를 생성합니다.
    """
    output_dir = Path(html_output_path).parent.resolve()
    assets_dir = output_dir / 'preview_assets'
    assets_dir.mkdir(exist_ok=True)

    print("--- 미리보기용 이미지 처리 시작 ---")
    processed_images_html = []
    for i, img_path in enumerate(image_paths):
        asset_name = f"processed_{i:04d}_{Path(img_path).stem}.jpg"
        asset_path_abs = assets_dir / asset_name
        
        try:
            smart_crop(img_path, str(asset_path_abs), target_size)
            asset_path_rel = asset_path_abs.relative_to(output_dir)
            
            processed_images_html.append(f"""
            <div class="img-wrapper" draggable="true" data-path="{asset_path_rel.as_posix()}">
                <img src="{asset_path_rel.as_posix()}" alt="{Path(img_path).name}">
                <div class="filename">{Path(img_path).name}</div>
            </div>
            """)
            print(f"  - 처리 완료: {img_path}")
        except Exception as e:
            print(f"❌ 스마트 크롭 실패 ({img_path}): {e}. 미리보기에서 제외됩니다.")
    print("--- 미리보기용 이미지 처리 완료 ---")

    images_div_content = "\n".join(processed_images_html)

    html_content = f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>영상 제작 미리보기</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen-Sans, Ubuntu, Cantarell, "Helvetica Neue", sans-serif; display: flex; flex-direction: column; align-items: center; background-color: #f8f9fa; color: #212529; }}
        h1, h2 {{ font-weight: 300; }}
        .container {{ border: 1px solid #dee2e6; border-radius: .25rem; padding: 1rem; margin: 1rem; width: 90%; background-color: #fff; box-shadow: 0 .125rem .25rem rgba(0,0,0,.075); }}
        #selected-images, #available-images {{ display: flex; flex-wrap: wrap; min-height: 210px; padding: 5px; border-radius: .25rem; background-color: #e9ecef; }}
        .img-wrapper {{ border: 1px solid #ced4da; border-radius: .25rem; margin: 5px; padding: 5px; text-align: center; cursor: grab; position: relative; background-color: #fff; transition: transform 0.2s ease-in-out; }}
        .img-wrapper:active {{ cursor: grabbing; transform: scale(1.05); }}
        .img-wrapper img {{ width: 120px; height: 213px; object-fit: cover; display: block; margin-bottom: 5px; }}
        .img-wrapper .filename {{ font-size: 11px; word-break: break-all; max-width: 120px; }}
        .placeholder {{ height: 245px; width: 130px; background: #f8f9fa; border: 2px dashed #adb5bd; margin: 5px; align-self: stretch; flex-shrink: 0; }}
        .controls {{ margin-top: 20px; }}
        button {{ font-size: 16px; padding: 10px 20px; cursor: pointer; background-color: #007bff; color: white; border: none; border-radius: .25rem; }}
        button:hover {{ background-color: #0056b3; }}
        .dragging {{ opacity: 0.5; }}
    </style>
</head>
<body>
    <h1>영상 제작 미리보기 및 순서 편집</h1>
    <p>아래 '사용 가능한 이미지'에서 '선택된 이미지' 영역으로 사진을 드래그하여 영상에 포함시키고, '선택된 이미지' 내에서 순서를 변경하세요.</p>
    <div class="container">
        <h2>선택된 이미지 (드래그하여 순서 변경)</h2>
        <div id="selected-images" class="droppable"></div>
    </div>
    <div class="container">
        <h2>사용 가능한 이미지</h2>
        <div id="available-images" class="droppable">{images_div_content}</div>
    </div>
    <div class="controls">
        <button id="download-json">순서 저장 (playlist.json 다운로드)</button>
    </div>
    <script>
        document.addEventListener('DOMContentLoaded', () => {{
            const containers = document.querySelectorAll('.droppable');
            let draggedItem = null;
            document.querySelectorAll('.img-wrapper').forEach(item => {{
                item.addEventListener('dragstart', () => {{ draggedItem = item; setTimeout(() => item.classList.add('dragging'), 0); }});
                item.addEventListener('dragend', () => {{ draggedItem.classList.remove('dragging'); draggedItem = null; }});
            }});
            containers.forEach(container => {{
                container.addEventListener('dragover', e => {{
                    e.preventDefault();
                    const afterElement = [...container.querySelectorAll('.img-wrapper:not(.dragging)')].reduce((closest, child) => {{
                        const box = child.getBoundingClientRect();
                        const offset = e.clientY - box.top - box.height / 2;
                        return (offset < 0 && offset > closest.offset) ? {{ offset: offset, element: child }} : closest;
                    }}, {{ offset: Number.NEGATIVE_INFINITY }}).element;
                    if (afterElement == null) {{ container.appendChild(draggedItem); }} else {{ container.insertBefore(draggedItem, afterElement); }}
                }});
            }});
            document.getElementById('download-json').addEventListener('click', () => {{
                const imagePaths = Array.from(document.querySelectorAll('#selected-images .img-wrapper')).map(el => el.dataset.path);
                if (imagePaths.length === 0) {{ alert('선택된 이미지가 없습니다. 이미지를 위쪽 영역으로 드래그해주세요.'); return; }}
                const data = {{ "images": imagePaths }};
                const blob = new Blob([JSON.stringify(data, null, 2)], {{ type: 'application/json' }});
                const a = document.createElement('a');
                a.href = URL.createObjectURL(blob); a.download = 'playlist.json'; a.click(); a.remove();
            }});
        }});
    </script>
</body>
</html>
    """
    with open(html_output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

def normalize_paths(paths):
    """
    입력된 경로 목록을 단일 문자열 리스트로 정규화합니다.
    argparse로부터 받은 리스트는 각 항목을 하나의 경로로 취급합니다.
    """
    if not paths:
        return []

    # argparse (nargs='*' or '+')는 항상 리스트를 반환합니다.
    # 리스트의 각 항목에 공백이 포함되어 있어도 하나의 경로로 간주합니다.
    if isinstance(paths, str):
        # 이 경우는 argparse 외부에서 호출될 때를 대비한 것입니다.
        return [p for p in re.split(r"[\s,]+", paths.strip()) if p]
    else:
        # 리스트인 경우, 내부 항목을 다시 분리하지 않습니다.
        return [str(p) for p in paths if p]


def split_media_paths(paths):
    paths = normalize_paths(paths)
    audio_paths = []
    image_paths = []
    for path in paths:
        ext = Path(path).suffix.lower()
        if ext in SUPPORTED_AUDIO_EXTS:
            audio_paths.append(path)
        elif ext in SUPPORTED_IMAGE_EXTS:
            image_paths.append(path)
        else:
            print(f"경고: 지원되지 않는 파일 형식이라 건너뜁니다: {path}")
    random.shuffle(image_paths)
    return audio_paths, image_paths


def validate_image_paths(image_paths):
    image_paths = normalize_paths(image_paths)
    validated = []
    for path in image_paths:
        ext = Path(path).suffix.lower()
        if ext not in SUPPORTED_IMAGE_EXTS:
            raise ValueError(f"지원되지 않는 이미지 파일 형식입니다: {path}")
        validated.append(path)
    if not validated:
        raise ValueError("이미지 파일 목록이 비어 있습니다. jpg/png/bmp/gif 형식의 파일을 하나 이상 전달하세요.")
    return validated


def validate_audio_path(audio_path):
    audio_path = str(audio_path)
    if not audio_path.lower().endswith(".mp3"):
        raise ValueError("지원되는 오디오 파일 형식은 .mp3 입니다.")
    return audio_path


def create_music_video(audio_path, image_paths, output_path, fps=24, target_size=(1080, 1920), process_images=True):
    """
    MP3 음악과 여러 장의 이미지를 사용하여 화면에 꽉 차는 쇼츠 비율(1080x1920)의 MP4 영상을 만듭니다.
    
    :param audio_path: MP3 파일 경로
    :param image_paths: 사용할 이미지 경로 리스트
    :param output_path: 저장할 MP4 파일 경로
    :param target_size: 출력 영상 해상도 (가로, 세로) - 기본값은 세로형 쇼츠(1080, 1920)
    """
    audio_path = validate_audio_path(audio_path)
    image_paths = validate_image_paths(image_paths)

    # 1. 오디오 파일 정보 읽기 (ffmpeg.probe 사용)
    try:
        probe = ffmpeg.probe(audio_path)
        audio_info = next((s for s in probe['streams'] if s['codec_type'] == 'audio'), None)
        if audio_info is None:
            raise ValueError(f"오디오 스트림을 찾을 수 없습니다: {audio_path}")
        total_duration = float(audio_info['duration'])
    except ffmpeg.Error as e:
        raise RuntimeError(f"오디오 파일 분석 중 오류 발생: {e.stderr.decode()}") from e

    target_w, target_h = target_size

    # 임시 디렉토리 생성
    temp_dir = tempfile.mkdtemp()

    try:
        if process_images:
            processed_image_paths = []
            # 2. 모든 이미지를 스마트 크롭으로 사전 처리
            print("--- 이미지 사전 처리 (스마트 크롭) 시작 ---")
            for i, img_path in enumerate(image_paths):
                try:
                    temp_crop_path = os.path.join(temp_dir, f"cropped_{i:04d}.jpg")
                    smart_crop(img_path, temp_crop_path, target_size)
                    processed_image_paths.append(temp_crop_path)
                except Exception as e:
                    print(f"❌ 스마트 크롭 실패 ({img_path}): {e}. 이 이미지는 건너뜁니다.")
            print("--- 이미지 사전 처리 완료 ---")
        else:
            print("--- JSON 입력 모드: 이미지 사전 처리를 건너뜁니다. ---")
            processed_image_paths = image_paths

        if not processed_image_paths:
            raise ValueError("처리할 이미지가 없습니다. 비디오를 생성할 수 없습니다.")

        # 3. 이미지 당 노출 시간 재계산
        num_images = len(processed_image_paths)
        if num_images == 0:
            raise ValueError("사용할 이미지가 없습니다. 비디오를 생성할 수 없습니다.")
        duration_per_image = total_duration / num_images
        print(f"총 {num_images}개의 이미지로 영상을 생성합니다. (장당 {duration_per_image:.2f}초)")

        temp_video_files = []
        concat_file_path = os.path.join(temp_dir, "files.txt")

        # 4. 각 이미지를 개별 비디오 클립으로 렌더링
        for i, cropped_img_path in enumerate(processed_image_paths):
            temp_output_path = os.path.join(temp_dir, f"clip_{i:04d}.mp4")

            # 이미지를 지정된 시간 동안 반복하는 비디오 스트림 생성
            stream = ffmpeg.input(cropped_img_path, loop=1, framerate=fps, t=duration_per_image)

            # 이미지가 사전 처리되었으므로 추가 스케일/크롭 필터 불필요
            stream = ffmpeg.filter(stream, 'format', 'yuv420p')

            # 임시 비디오 파일로 출력
            output_stream = ffmpeg.output(stream, temp_output_path, vcodec="libx264", r=fps, threads=4)

            try:
                output_stream.run(overwrite_output=True, capture_stdout=True, capture_stderr=True)
            except ffmpeg.Error as e:
                raise RuntimeError(f"임시 클립 생성 중 오류 발생 (이미지: {cropped_img_path}): {e.stderr.decode()}") from e

            temp_video_files.append(temp_output_path)

        # 4. 생성된 임시 비디오 파일 목록을 텍스트 파일에 작성
        with open(concat_file_path, "w") as f:
            for video_file in temp_video_files:
                f.write(f"file '{os.path.abspath(video_file)}'\n")

        # 6. 임시 비디오들을 하나로 합치고 오디오를 추가
        video_stream = ffmpeg.input(concat_file_path, format='concat', safe=0)
        audio_stream = ffmpeg.input(audio_path)

        # 최종 파일로 출력
        stream = ffmpeg.output(
            video_stream,
            audio_stream['a'],
            output_path,
            vcodec="copy",
            acodec="aac",
            threads=4,
            shortest=None
        )

        try:
            stream.run(overwrite_output=True, capture_stdout=True, capture_stderr=True)
        except ffmpeg.Error as e:
            raise RuntimeError(f"최종 영상 병합 중 오류 발생: {e.stderr.decode()}") from e

    finally:
        # 7. 임시 파일 및 디렉토리 정리
        shutil.rmtree(temp_dir)

    print(f"👍 영상 제작 완료! 저장 위치: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="MP3 오디오와 이미지 파일로 세로형 쇼츠 MP4 영상을 생성합니다."
    )
    parser.add_argument("files", nargs="*", help="mp3 및 이미지 파일 경로. 확장자로 자동 분류됩니다.")
    parser.add_argument("-a", "--audio", help="mp3 오디오 파일 경로")
    parser.add_argument("-i", "--images", nargs="+", help="이미지 파일 경로 목록 (jpg/png/bmp/gif)")
    parser.add_argument("-o", "--output", default="shorts_music_video.mp4", help="출력 MP4 파일 경로")
    parser.add_argument("--fps", type=int, default=24, help="출력 비디오 프레임 레이트")
    parser.add_argument("--preview", help="HTML 미리보기 페이지를 생성하고, 처리된 이미지들을 'preview_assets' 폴더에 저장합니다.")
    parser.add_argument("--input-json", help="이미지 순서가 담긴 JSON 파일을 입력받아 영상을 생성합니다.")
    parser.add_argument(
        "--target-size",
        nargs=2,
        type=int,
        metavar=("WIDTH", "HEIGHT"),
        default=(1080, 1920),
        help="출력 영상 크기: WIDTH HEIGHT (기본값 1080 1920)"
    )
    args = parser.parse_args()

    audio_paths = []
    image_paths = []

    if args.audio:
        audio_paths.append(args.audio)
    if args.images:
        image_paths.extend(args.images)
    if args.files:
        file_audio_paths, file_image_paths = split_media_paths(args.files)
        audio_paths.extend(file_audio_paths)
        image_paths.extend(file_image_paths)

    if args.preview:
        if not image_paths:
            raise ValueError("미리보기 생성을 위해서는 이미지 파일을 하나 이상 지정하세요.")
        if not args.preview.lower().endswith('.html'):
            raise ValueError("--preview 값은 .html 파일 경로여야 합니다.")
        generate_preview_page(image_paths, args.preview, tuple(args.target_size))
        print(f"\n✅ 미리보기 페이지 생성 완료: {os.path.abspath(args.preview)}")
        print("   - 처리된 이미지들은 'preview_assets' 폴더에 저장되었습니다.")
        print("   - HTML 파일을 열어 순서를 편집하고 JSON 파일을 다운로드하세요.")
        return

    # --- 이하 영상 제작 로직 ---

    process_images_flag = True
    if args.input_json:
        print(f"--- JSON 파일 '{args.input_json}'을 기반으로 영상 생성을 시작합니다. ---")
        with open(args.input_json, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # JSON 파일 위치를 기준으로 상대 경로 해석
        json_dir = Path(args.input_json).parent.resolve()
        image_paths = [str(json_dir / p) for p in data['images']]
        process_images_flag = False

    if not image_paths:
        raise ValueError("영상 제작을 위한 이미지가 없습니다. 이미지 파일을 직접 지정하거나 --input-json을 사용하세요.")

    if not audio_paths:
        raise ValueError("오디오 파일이 필요합니다. 하나의 .mp3 파일을 지정하세요.")
    if len(audio_paths) > 1:
        raise ValueError("오디오 파일은 하나만 지정해야 합니다.")

    create_music_video(
        audio_path=audio_paths[0],
        image_paths=image_paths,
        output_path=args.output,
        fps=args.fps,
        target_size=tuple(args.target_size),
        process_images=process_images_flag,
    )


if __name__ == "__main__":
    main()