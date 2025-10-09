import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from video_processor import *

class ModernGUI:
    def __init__(self, root):
        self.root = root
        self.current_video_path = None
        self.setup_gui()

    def setup_gui(self):
        self.root.title("Black Frame Detector")
        self.root.geometry("900x750")
        self.root.configure(bg="#2C2C2C")
        self.root.resizable(True, True)
        self.setup_styles()

        self.main_frame = ttk.Frame(self.root, style="Main.TFrame")
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        self.create_header()
        self.create_input_section()
        self.create_threshold_section()
        self.create_analyze_button()
        self.create_results_section()
        self.create_status_bar()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        bg_color = "#2C2C2C"
        card_bg = "#3C3C3C"
        accent_color = "#4A90E2"
        text_color = "#FFFFFF"

        style.configure("Main.TFrame", background=bg_color)
        style.configure("Card.TFrame", background=card_bg)
        style.configure("Header.TFrame", background=bg_color)

        style.configure("Title.TLabel", background=bg_color, foreground=text_color, font=('Arial', 18, 'bold'))
        style.configure("Subtitle.TLabel", background=bg_color, foreground=text_color, font=('Arial', 12))
        style.configure("Card.TLabel", background=card_bg, foreground=text_color, font=('Arial', 10))

        style.configure("Accent.TButton", background=accent_color, foreground=text_color,
                        font=('Arial', 11, 'bold'))
        style.map("Accent.TButton", background=[('active', '#357ABD'), ('pressed', '#2D6AA1')])

        style.configure("Secondary.TButton", background=card_bg, foreground=text_color, font=('Arial', 10))
        style.map("Secondary.TButton", background=[('active', '#4C4C4C'), ('pressed', '#5C5C5C')])

        style.configure("Custom.TEntry", fieldbackground=card_bg, foreground=text_color,
                        insertcolor=text_color)

        style.configure("Custom.Horizontal.TProgressbar", background=accent_color,
                        troughcolor=card_bg)

    def create_header(self):
        header_frame = ttk.Frame(self.main_frame, style="Header.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 20))
        ttk.Label(header_frame, text="Black Frame Detector", style="Title.TLabel").pack(pady=(0, 5))
        ttk.Label(header_frame, text="Обнаружение черных кадров в видеофайлах", style="Subtitle.TLabel").pack()

    def create_input_section(self):
        input_card = ttk.Frame(self.main_frame, style="Card.TFrame")
        input_card.pack(fill=tk.X, pady=(0, 15))
        input_card.configure(relief="solid", borderwidth=1)

        ttk.Label(input_card, text="Выбор видеофайла", style="Card.TLabel").pack(anchor=tk.W, padx=15, pady=(15, 10))

        input_frame = ttk.Frame(input_card, style="Card.TFrame")
        input_frame.pack(fill=tk.X, padx=15, pady=(0, 15))

        self.path_var = tk.StringVar()
        self.path_entry = ttk.Entry(input_frame, textvariable=self.path_var, style="Custom.TEntry", font=('Arial', 11))
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)

        browse_btn = ttk.Button(input_frame, text="Обзор", command=self.browse_file, style="Secondary.TButton")
        browse_btn.pack(side=tk.RIGHT, padx=(10, 0), ipadx=15, ipady=8)

    def create_threshold_section(self):
        thresh_card = ttk.Frame(self.main_frame, style="Card.TFrame")
        thresh_card.pack(fill=tk.X, pady=(0, 15))
        thresh_card.configure(relief="solid", borderwidth=1)

        ttk.Label(thresh_card, text="Порог яркости (0–255)", style="Card.TLabel").pack(anchor=tk.W, padx=15, pady=(15, 10))

        thresh_frame = ttk.Frame(thresh_card, style="Card.TFrame")
        thresh_frame.pack(fill=tk.X, padx=15, pady=(0, 15))

        self.threshold_var = tk.StringVar(value="5")
        vcmd = (self.root.register(self.validate_threshold), '%P')
        thresh_entry = ttk.Entry(thresh_frame, textvariable=self.threshold_var, style="Custom.TEntry",
                                 font=('Arial', 11), width=10, validate='key', validatecommand=vcmd)
        thresh_entry.pack(side=tk.LEFT)

        ttk.Label(thresh_frame, text=" (меньше = чувствительнее)", style="Card.TLabel").pack(side=tk.LEFT, padx=(10, 0))

    def validate_threshold(self, value):
        if value == "":
            return True
        if value.isdigit() and 0 <= int(value) <= 255:
            return True
        return False

    def create_analyze_button(self):
        self.analyze_btn = ttk.Button(self.main_frame, text="Начать анализ", command=self.start_analysis,
                                      style="Accent.TButton")
        self.analyze_btn.pack(fill=tk.X, pady=(0, 15), ipady=12)

    def create_results_section(self):
        results_card = ttk.Frame(self.main_frame, style="Card.TFrame")
        results_card.pack(fill=tk.BOTH, expand=True)
        results_card.configure(relief="solid", borderwidth=1)

        ttk.Label(results_card, text="Результаты", style="Card.TLabel").pack(anchor=tk.W, padx=15, pady=15)

        text_frame = ttk.Frame(results_card, style="Card.TFrame")
        text_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.results_text = tk.Text(text_frame, yscrollcommand=scrollbar.set,
                                    bg="#3C3C3C", fg="#FFFFFF", font=('Courier', 10),
                                    insertbackground="#FFFFFF", selectbackground="#4A90E2",
                                    wrap=tk.WORD, relief="flat", padx=10, pady=10)
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.results_text.config(state=tk.DISABLED)
        scrollbar.config(command=self.results_text.yview)

    def create_status_bar(self):
        self.status_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        self.status_frame.pack(fill=tk.X, pady=(10, 0))

        self.status_label = ttk.Label(self.status_frame, text="Готов к работе", style="Subtitle.TLabel")
        self.status_label.pack(side=tk.LEFT)

        self.progress = ttk.Progressbar(self.status_frame, style="Custom.Horizontal.TProgressbar", mode='determinate')
        self.time_label = ttk.Label(self.status_frame, text="", style="Subtitle.TLabel")

    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Выберите видеофайл",
            filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv *.wmv"), ("All files", "*.*")]
        )
        if filename:
            self.path_var.set(filename)
            self.current_video_path = filename
            self.show_video_info()

    def show_video_info(self):
        """Показывает информацию о видео сразу после выбора"""
        fps, total_frames, info = get_video_info(self.current_video_path)
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        if fps is None:
            self.results_text.insert(tk.END, info)
            self.analyze_btn.config(state=tk.DISABLED)
        else:
            self.results_text.insert(tk.END, info + "\n")
            self.analyze_btn.config(state=tk.NORMAL)
        self.results_text.config(state=tk.DISABLED)

    def start_analysis(self):
        video_path = self.path_var.get().strip()
        if not video_path or not os.path.exists(video_path):
            messagebox.showerror("Ошибка", "Пожалуйста, выберите корректный видеофайл")
            return

        try:
            threshold = int(self.threshold_var.get())
        except ValueError:
            threshold = 5

        self.analyze_btn.config(state=tk.DISABLED)
        self.progress.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))
        self.time_label.pack(side=tk.RIGHT, padx=(10, 0))
        self.status_label.config(text="Анализ видео...")

        thread = threading.Thread(target=self.analyze_video, args=(video_path, threshold))
        thread.daemon = True
        thread.start()

    def analyze_video(self, video_path, threshold):
        def progress_callback(frame, total, remaining):
            percent = (frame / total) * 100
            mins, secs = divmod(int(remaining), 60)
            self.root.after(0, self.update_progress, percent, mins, secs)

        try:
            result = find_black_frames(video_path, threshold=threshold, progress_callback=progress_callback)
            self.root.after(0, self.display_results, result)
        except Exception as e:
            error_msg = f"Произошла ошибка:\n{str(e)}"
            self.root.after(0, self.display_results, error_msg)

    def update_progress(self, percent, mins, secs):
        self.progress['value'] = percent
        self.time_label.config(text=f"~{mins}м {secs}с осталось")

    def display_results(self, result):
        self.progress.stop()
        self.progress.pack_forget()
        self.time_label.pack_forget()
        self.analyze_btn.config(state=tk.NORMAL)
        self.status_label.config(text="Анализ завершён")

        # Добавляем результат к уже показанной информации о видео
        self.results_text.config(state=tk.NORMAL)
        current = self.results_text.get(1.0, tk.END).strip()
        if "📁 Файл:" in current:
            # Уже есть инфо — добавляем результат после неё
            self.results_text.insert(tk.END, "\n" + "="*50 + "\n")
            self.results_text.insert(tk.END, result)
        else:
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, result)
        self.results_text.config(state=tk.DISABLED)
        self.results_text.see(tk.END)


def main():
    root = tk.Tk()
    app = ModernGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()