import cv2
import numpy as np
import os
import time

def format_timestamp(seconds, fps):
    """Форматирует время в ЧЧ:ММ:СС.ммм"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = (seconds - int(seconds)) * 1000
    frame = round(milliseconds / (1000 / fps))
    
    return f"time: {hours:02d}:{minutes:02d}:{secs:02d}.{frame}"

def get_video_info(video_path):
    """Возвращает FPS, total_frames и строку с информацией или ошибку"""
    if not os.path.exists(video_path):
        return None, None, f"❌ Файл не найден: {video_path}"
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return None, None, "❌ Не удалось открыть видеофайл"
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps if fps > 0 else 0
    cap.release()
    
    if fps <= 0 or total_frames <= 0:
        return None, None, "❌ Некорректные метаданные видео"
    
    info = (
        f"📁 Файл: {os.path.basename(video_path)}\n"
        f"⏱️ Длительность: {format_timestamp(duration, fps)}\n"
        f"📊 FPS: {fps:.2f}\n"
        f"🖼️ Всего кадров: {total_frames}\n"
    )
    return fps, total_frames, info

def find_black_frames(video_path, threshold=5, progress_callback=None):
    """
    Анализирует видео на чёрные кадры.
    progress_callback(frame_count, total_frames) — для обновления прогресса.
    """
    fps, total_frames, _ = get_video_info(video_path)
    if fps is None:
        return "Ошибка при получении информации о видео"

    cap = cv2.VideoCapture(video_path)
    black_frames_time = []
    current_sequence = None

    start_time = time.time()

    for frame_count in range(total_frames):
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        avg_brightness = np.mean(gray)
        timestamp = frame_count / fps

        if avg_brightness < threshold:
            if current_sequence is None:
                current_sequence = {'start_time': timestamp, 'end_time': timestamp}
            else:
                current_sequence['end_time'] = timestamp
        else:
            if current_sequence is not None:
                black_frames_time.append(current_sequence.copy())
                current_sequence = None

        # Обратный вызов для обновления прогресса
        if progress_callback and frame_count % max(1, total_frames // 100) == 0:
            elapsed = time.time() - start_time
            if frame_count > 0:
                estimated_total = elapsed / frame_count * total_frames
                remaining = max(0, estimated_total - elapsed)
                progress_callback(frame_count, total_frames, remaining)

    if current_sequence is not None:
        black_frames_time.append(current_sequence)

    # Формируем результат
    if not black_frames_time:
        return "✅ Черные кадры не обнаружены"
    else:
        result = f"🔍 Найдено последовательностей: {len(black_frames_time)}\n\n"
        for i, seq in enumerate(black_frames_time, 1):
            start = format_timestamp(seq['start_time'], fps)
            end = format_timestamp(seq['end_time'], fps)
            result += f"{i}: {start} - {end}\n"
        return result