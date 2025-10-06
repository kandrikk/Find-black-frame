import cv2
import numpy as np
import os

def format_timestamp(seconds, fps):
    """Форматирует время в ЧЧ:ММ:СС.ммм"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = (seconds - int(seconds)) * 1000
    frame = round(milliseconds / (1000 / fps))
    
    return f"time: {hours:02d}:{minutes:02d}:{secs:02d}.{frame}"

def find_black_frames(video_path, threshold=5):
    # Проверяем существование файла
    if not os.path.exists(video_path):
        return f"❌ Файл {video_path} не найден!"
    
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        return "❌ Не удалось открыть видеофайл"
    
    # Получаем информацию о видео
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    result_text = f"FPS: {fps:.2f}, Кадров: {total_frames}\n\n"

    black_frames_time = []
    current_sequence = None

    for frame_count in range(total_frames):
        ret, frame = cap.read()
        
        if not ret:
            break
            
        # Проверяем, является ли кадр черным
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        avg_brightness = np.mean(gray)

        timestamp = frame_count / fps
        
        if avg_brightness < threshold: 
            if current_sequence is None:
                current_sequence = {
                    'start_time': timestamp,
                    'end_time': timestamp
                }
            else:
                current_sequence['end_time'] = timestamp
        else:
            if current_sequence is not None:
                black_frames_time.append(current_sequence.copy())
                current_sequence = None
    
    # Добавляем последнюю последовательность, если видео заканчивается на черном кадре
    if current_sequence is not None:
        black_frames_time.append(current_sequence)
    
    # Формируем результат
    if not black_frames_time:
        result_text += "✅ Черные кадры не обнаружены"
    else:
        result_text += f"🔍 Найдено последовательностей: {len(black_frames_time)}\n\n"
        for i, seq in enumerate(black_frames_time, 1):
            start = format_timestamp(seq['start_time'], fps)
            end = format_timestamp(seq['end_time'], fps)
            result_text += f"{i}: {start} - {end}\n"
    
    cap.release()
    return result_text