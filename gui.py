import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from video_processor import find_black_frames

class ModernGUI:
    def __init__(self, root):
        self.root = root
        self.setup_gui()
        
    def setup_gui(self):
        self.root.title("Black Frame Detector")
        self.root.geometry("950x750")
        self.root.configure(bg="#1E1E1E")
        self.root.resizable(True, True)
        self.root.minsize(800, 600)
        
        # Настройка стилей
        self.setup_styles()
        
        # Основной контейнер с отступами
        self.main_frame = ttk.Frame(self.root, style="Main.TFrame")
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        self.create_header()
        self.create_input_section()
        self.create_analyze_button()
        self.create_results_section()
        self.create_status_bar()
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Цвета
        bg_main = "#1E1E1E"
        card_bg = "#2D2D2D"
        card_border = "#444444"
        accent = "#6C5CE7"  # Фиолетовый акцент — современно и контрастно
        accent_hover = "#5D4AE0"
        accent_press = "#4B3DB8"
        text_primary = "#F8F9FA"
        text_secondary = "#B0B0B0"
        success = "#00B894"
        error = "#FF7675"
        
        # Фон приложения
        style.configure("Main.TFrame", background=bg_main)
        style.configure("Card.TFrame", background=card_bg, relief="flat")
        style.configure("Header.TFrame", background=bg_main)
        
        # Заголовки
        style.configure("Title.TLabel", 
                       background=bg_main, 
                       foreground=text_primary, 
                       font=('Segoe UI', 24, 'bold'))
        style.configure("Subtitle.TLabel", 
                       background=bg_main, 
                       foreground=text_secondary, 
                       font=('Segoe UI', 13))
        style.configure("CardTitle.TLabel", 
                       background=card_bg, 
                       foreground=accent, 
                       font=('Segoe UI', 12, 'bold'))
        style.configure("CardLabel.TLabel", 
                       background=card_bg, 
                       foreground=text_secondary, 
                       font=('Segoe UI', 10))
        
        # Кнопки
        style.configure("Accent.TButton",
                       background=accent,
                       foreground=text_primary,
                       font=('Segoe UI', 12, 'bold'),
                       borderwidth=0,
                       focuscolor=accent)
        style.map("Accent.TButton",
                 background=[('active', accent_hover), ('pressed', accent_press)],
                 relief=[('pressed', 'sunken')])
        
        style.configure("Secondary.TButton",
                       background=card_bg,
                       foreground=text_primary,
                       font=('Segoe UI', 11),
                       borderwidth=1,
                       relief="flat")
        style.map("Secondary.TButton",
                 background=[('active', '#3A3A3A'), ('pressed', '#454545')],
                 foreground=[('active', accent)])
        
        # Поле ввода
        style.configure("Custom.TEntry",
                       fieldbackground=card_bg,
                       foreground=text_primary,
                       insertcolor=text_primary,
                       selectbackground=accent,
                       bordercolor=card_border,
                       lightcolor=card_border,
                       darkcolor=card_border,
                       relief="flat")
        
        # Прогресс-бар
        style.configure("Custom.Horizontal.TProgressbar",
                       background=accent,
                       troughcolor=card_bg,
                       borderwidth=0,
                       thickness=6)
    
    def create_header(self):
        header_frame = ttk.Frame(self.main_frame, style="Header.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 30))
        
        title = ttk.Label(header_frame, text="Black Frame Detector", style="Title.TLabel")
        title.pack()
        
        subtitle = ttk.Label(header_frame, 
                           text="Точный анализ черных кадров в ваших видео", 
                           style="Subtitle.TLabel")
        subtitle.pack(pady=(5, 0))
    
    def create_input_section(self):
        # Имитация тени через вложенные рамки
        shadow_frame = tk.Frame(self.main_frame, bg="#252525")
        shadow_frame.pack(fill=tk.X, pady=(0, 20))
        
        input_card = ttk.Frame(shadow_frame, style="Card.TFrame")
        input_card.pack(fill=tk.X, padx=2, pady=2)  # создаёт эффект тени
        
        card_title = ttk.Label(input_card, text="📁 Видеофайл", style="CardTitle.TLabel")
        card_title.pack(anchor=tk.W, padx=20, pady=(18, 12))
        
        input_frame = ttk.Frame(input_card, style="Card.TFrame")
        input_frame.pack(fill=tk.X, padx=20, pady=(0, 18))
        
        self.path_var = tk.StringVar()
        self.path_entry = ttk.Entry(input_frame, textvariable=self.path_var, 
                                   style="Custom.TEntry", font=('Segoe UI', 11))
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=10)
        
        browse_btn = ttk.Button(input_frame, text="Обзор", 
                               command=self.browse_file, style="Secondary.TButton")
        browse_btn.pack(side=tk.RIGHT, padx=(12, 0), ipadx=12, ipady=6)
    
    def create_analyze_button(self):
        self.analyze_btn = ttk.Button(self.main_frame, text="🔍 Начать анализ", 
                                     command=self.start_analysis, style="Accent.TButton")
        self.analyze_btn.pack(fill=tk.X, ipady=14, pady=(0, 25))
        # Эффект наведения (Tkinter не поддерживает :hover, но можно через bind)
        self.analyze_btn.bind("<Enter>", lambda e: self.analyze_btn.configure(style="AccentHover.TButton"))
        self.analyze_btn.bind("<Leave>", lambda e: self.analyze_btn.configure(style="Accent.TButton"))
        # Доп. стиль для hover (добавим его)
        style = ttk.Style()
        style.configure("AccentHover.TButton", background="#7A6BFF", foreground="#FFFFFF", font=('Segoe UI', 12, 'bold'))
        style.map("AccentHover.TButton", background=[('active', '#6C5CE7')])
    
    def create_results_section(self):
        shadow_frame = tk.Frame(self.main_frame, bg="#252525")
        shadow_frame.pack(fill=tk.BOTH, expand=True)
        
        results_card = ttk.Frame(shadow_frame, style="Card.TFrame")
        results_card.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        results_title = ttk.Label(results_card, text="📊 Результаты", style="CardTitle.TLabel")
        results_title.pack(anchor=tk.W, padx=20, pady=18)
        
        text_frame = ttk.Frame(results_card, style="Card.TFrame")
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 18))
        
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.results_text = tk.Text(text_frame, 
                                   yscrollcommand=scrollbar.set,
                                   bg="#2D2D2D",
                                   fg="#E0E0E0",
                                   font=('Consolas', 11),  # моноширинный — круто для логов!
                                   insertbackground="#FFFFFF",
                                   selectbackground="#6C5CE7",
                                   wrap=tk.NONE,  # горизонтальный скролл при длинных строках
                                   relief="flat",
                                   padx=12,
                                   pady=12,
                                   borderwidth=0)
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.results_text.config(state=tk.DISABLED)
        
        scrollbar.config(command=self.results_text.yview)
        
        # Горизонтальный скролл (если нужно)
        h_scrollbar = ttk.Scrollbar(text_frame, orient=tk.HORIZONTAL, command=self.results_text.xview)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.results_text.config(xscrollcommand=h_scrollbar.set)
    
    def create_status_bar(self):
        self.status_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        self.status_frame.pack(fill=tk.X, pady=(15, 0))
        
        self.status_label = ttk.Label(self.status_frame, text="✅ Готов к работе", 
                                     style="Subtitle.TLabel")
        self.status_label.pack(side=tk.LEFT)
        
        self.progress = ttk.Progressbar(self.status_frame, style="Custom.Horizontal.TProgressbar",
                                       mode='indeterminate', length=200)
    
    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Выберите видеофайл",
            filetypes=[
                ("Видео", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm"),
                ("Все файлы", "*.*")
            ]
        )
        if filename:
            self.path_var.set(filename)
            self.status_label.config(text="📁 Файл выбран")
    
    def start_analysis(self):
        video_path = self.path_var.get().strip()
        if not video_path:
            messagebox.showerror("Ошибка", "Пожалуйста, выберите видеофайл")
            return
        
        self.analyze_btn.config(state=tk.DISABLED)
        self.progress.pack(side=tk.RIGHT, padx=(20, 0))
        self.progress.start()
        self.status_label.config(text="⏳ Анализ видео...")
        
        thread = threading.Thread(target=self.analyze_video, args=(video_path,), daemon=True)
        thread.start()
    
    def analyze_video(self, video_path):
        try:
            result = find_black_frames(video_path)
            self.root.after(0, self.display_results, result, True)
        except Exception as e:
            error_msg = f"❌ Ошибка: {str(e)}"
            self.root.after(0, self.display_results, error_msg, False)
    
    def display_results(self, result, success=True):
        self.progress.stop()
        self.progress.pack_forget()
        self.analyze_btn.config(state=tk.NORMAL)
        
        status_text = "✅ Анализ завершён" if success else "⚠️ Анализ завершён с ошибкой"
        self.status_label.config(text=status_text)
        
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, result)
        self.results_text.config(state=tk.DISABLED)
        self.results_text.see(tk.END)

def main():
    root = tk.Tk()
    # Улучшаем внешний вид на Windows/macOS
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    
    app = ModernGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()