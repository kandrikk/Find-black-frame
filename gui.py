import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from video_processor import find_black_frames

class ModernGUI:
    def __init__(self, root):
        self.root = root
        self.setup_gui()
        
    def setup_gui(self):
        # Настройка главного окна
        self.root.title("Black Frame Detector")
        self.root.geometry("900x700")
        self.root.configure(bg="#2C2C2C")
        self.root.resizable(True, True)
        
        # Создаем стиль для виджетов
        self.setup_styles()
        
        # Создаем основной фрейм
        self.main_frame = ttk.Frame(self.root, style="Main.TFrame")
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Заголовок
        self.create_header()
        
        # Область ввода
        self.create_input_section()
        
        # Кнопка анализа
        self.create_analyze_button()
        
        # Область результатов
        self.create_results_section()
        
        # Статус бар
        self.create_status_bar()
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Цветовая схема
        bg_color = "#2C2C2C"
        card_bg = "#3C3C3C"
        accent_color = "#4A90E2"
        text_color = "#FFFFFF"
        success_color = "#4CAF50"
        warning_color = "#FF9800"
        
        # Стили для фреймов
        style.configure("Main.TFrame", background=bg_color)
        style.configure("Card.TFrame", background=card_bg)
        style.configure("Header.TFrame", background=bg_color)
        
        # Стили для меток
        style.configure("Title.TLabel", background=bg_color, foreground=text_color, 
                       font=('Arial', 18, 'bold'))
        style.configure("Subtitle.TLabel", background=bg_color, foreground=text_color, 
                       font=('Arial', 12))
        style.configure("Card.TLabel", background=card_bg, foreground=text_color,
                       font=('Arial', 10))
        
        # Стили для кнопок
        style.configure("Accent.TButton", background=accent_color, foreground=text_color,
                       font=('Arial', 11, 'bold'), focuscolor=style.configure(".")["background"])
        style.map("Accent.TButton",
                 background=[('active', '#357ABD'), ('pressed', '#2D6AA1')])
        
        style.configure("Secondary.TButton", background=card_bg, foreground=text_color,
                       font=('Arial', 10))
        style.map("Secondary.TButton",
                 background=[('active', '#4C4C4C'), ('pressed', '#5C5C5C')])
        
        # Стиль для поля ввода
        style.configure("Custom.TEntry", fieldbackground=card_bg, foreground=text_color,
                       insertcolor=text_color, borderwidth=2, relief="solid")
        
        # Стиль для прогресс-бара
        style.configure("Custom.Horizontal.TProgressbar", background=accent_color,
                       troughcolor=card_bg, borderwidth=0, lightcolor=accent_color,
                       darkcolor=accent_color)
    
    def create_header(self):
        header_frame = ttk.Frame(self.main_frame, style="Header.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title = ttk.Label(header_frame, text="Black Frame Detector", style="Title.TLabel")
        title.pack(pady=(0, 5))
        
        subtitle = ttk.Label(header_frame, 
                           text="Обнаружение черных кадров в видеофайлах", 
                           style="Subtitle.TLabel")
        subtitle.pack()
    
    def create_input_section(self):
        input_card = ttk.Frame(self.main_frame, style="Card.TFrame")
        input_card.pack(fill=tk.X, pady=(0, 15))
        input_card.configure(relief="solid", borderwidth=1)
        
        # Заголовок карточки
        card_title = ttk.Label(input_card, text="Выбор видеофайла", style="Card.TLabel")
        card_title.pack(anchor=tk.W, padx=15, pady=(15, 10))
        
        # Фрейм для поля ввода и кнопки обзора
        input_frame = ttk.Frame(input_card, style="Card.TFrame")
        input_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # Поле ввода пути
        self.path_var = tk.StringVar()
        self.path_entry = ttk.Entry(input_frame, textvariable=self.path_var, 
                                   style="Custom.TEntry", font=('Arial', 11))
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        
        # Кнопка обзора
        browse_btn = ttk.Button(input_frame, text="Обзор", 
                               command=self.browse_file, style="Secondary.TButton")
        browse_btn.pack(side=tk.RIGHT, padx=(10, 0), ipadx=15, ipady=8)
    
    def create_analyze_button(self):
        self.analyze_btn = ttk.Button(self.main_frame, text="Начать анализ", 
                                     command=self.start_analysis, style="Accent.TButton")
        self.analyze_btn.pack(fill=tk.X, pady=(0, 15), ipady=12)
    
    def create_results_section(self):
        results_card = ttk.Frame(self.main_frame, style="Card.TFrame")
        results_card.pack(fill=tk.BOTH, expand=True)
        results_card.configure(relief="solid", borderwidth=1)
        
        # Заголовок карточки результатов
        results_title = ttk.Label(results_card, text="Результаты анализа", style="Card.TLabel")
        results_title.pack(anchor=tk.W, padx=15, pady=15)
        
        # Текстовое поле для результатов с прокруткой
        text_frame = ttk.Frame(results_card, style="Card.TFrame")
        text_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Вертикальная полоса прокрутки
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Текстовое поле
        self.results_text = tk.Text(text_frame, yscrollcommand=scrollbar.set, 
                                   bg="#3C3C3C", fg="#FFFFFF", font=('Arial', 10),
                                   insertbackground="#FFFFFF", selectbackground="#4A90E2",
                                   wrap=tk.WORD, relief="flat", padx=10, pady=10)
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.results_text.config(state=tk.DISABLED)
        
        scrollbar.config(command=self.results_text.yview)
    
    def create_status_bar(self):
        self.status_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        self.status_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.status_label = ttk.Label(self.status_frame, text="Готов к работе", 
                                     style="Subtitle.TLabel")
        self.status_label.pack(side=tk.LEFT)
        
        self.progress = ttk.Progressbar(self.status_frame, style="Custom.Horizontal.TProgressbar",
                                       mode='indeterminate')
    
    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Выберите видеофайл",
            filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv *.wmv"), ("All files", "*.*")]
        )
        if filename:
            self.path_var.set(filename)
    
    def start_analysis(self):
        video_path = self.path_var.get().strip()
        
        if not video_path:
            messagebox.showerror("Ошибка", "Пожалуйста, выберите видеофайл")
            return
        
        # Блокируем кнопку и показываем прогресс
        self.analyze_btn.config(state=tk.DISABLED)
        self.progress.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        self.progress.start()
        self.status_label.config(text="Анализ видео...")
        
        # Запускаем анализ в отдельном потоке
        thread = threading.Thread(target=self.analyze_video, args=(video_path,))
        thread.daemon = True
        thread.start()
    
    def analyze_video(self, video_path):
        try:
            # Вызываем функцию анализа
            result = find_black_frames(video_path)
            
            # Обновляем GUI в основном потоке
            self.root.after(0, self.display_results, result)
            
        except Exception as e:
            error_msg = f"Произошла ошибка при анализе: {str(e)}"
            self.root.after(0, self.display_results, error_msg)
    
    def display_results(self, result):
        # Останавливаем прогресс-бар
        self.progress.stop()
        self.progress.pack_forget()
        
        # Разблокируем кнопку
        self.analyze_btn.config(state=tk.NORMAL)
        
        # Обновляем статус
        self.status_label.config(text="Анализ завершен")
        
        # Отображаем результаты
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, result)
        self.results_text.config(state=tk.DISABLED)
        
        # Прокручиваем к началу
        self.results_text.see(1.0)

def main():
    root = tk.Tk()
    app = ModernGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()