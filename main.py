import cv2
import numpy as np
import os
import sys
from tkinter import *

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
        print(f"Файл {video_path} не найден!")
        return
    
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print("Не удалось открыть видеофайл")
        return
    
    # Получаем информацию о видео
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"Анализ видео: {video_path}")
    print(f"FPS: {fps:.2f}, Кадров: {total_frames}")
    print("Поиск черных кадров...")
    
    for frame_count in range(total_frames):
        ret, frame = cap.read()
        
        if not ret:
            break
            
        # Проверяем, является ли кадр черным
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        avg_brightness = np.mean(gray)
        
        if avg_brightness < threshold:
            timestamp = frame_count / fps
            time_str = format_timestamp(timestamp, fps)
            print(time_str)
    
    cap.release()

def main():
    if len(sys.argv) > 1:
        video_file = sys.argv[1]
    else:
        video_file = input("Введите путь к видеофайлу: ").strip().strip('"')
    
    # Убедимся, что файл существует
    if not os.path.exists(video_file):
        print(f"Ошибка: Файл '{video_file}' не существует!")
        return
    
    find_black_frames(video_file)

if __name__ == "__main__":
    main()