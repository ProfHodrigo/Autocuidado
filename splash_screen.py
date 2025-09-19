import tkinter as tk
from tkinter import ttk
import random
import threading
import time
from config import HEALTH_TIPS, MAIN_COLOR, BACKGROUND_COLOR, TEXT_COLOR

class SplashScreen:
    def __init__(self, parent_callback=None):
        self.parent_callback = parent_callback
        if parent_callback:
            # Se tem callback, criar como Toplevel (janela filha)
            # Mas primeiro precisamos de um root principal
            temp_root = tk.Tk()
            temp_root.withdraw()
            self.root = tk.Toplevel(temp_root)
            self.temp_root = temp_root
        else:
            # Se não tem callback, criar como janela principal
            self.root = tk.Tk()
            self.temp_root = None
        self.root.title("AutoCuidado - Carregando...")
        
        # Configurações da janela
        width, height = 500, 300
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.configure(bg=BACKGROUND_COLOR)
        self.root.resizable(False, False)
        self.root.overrideredirect(True)  # Remove bordas da janela
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Logo/Título
        title_label = tk.Label(
            main_frame,
            text="🏥 AutoCuidado",
            font=("Arial", 24, "bold"),
            fg=MAIN_COLOR,
            bg=BACKGROUND_COLOR
        )
        title_label.pack(pady=(0, 10))
        
        subtitle_label = tk.Label(
            main_frame,
            text="Monitor de Saúde Pessoal",
            font=("Arial", 12),
            fg=TEXT_COLOR,
            bg=BACKGROUND_COLOR
        )
        subtitle_label.pack(pady=(0, 20))
        
        # Área da dica de saúde
        tip_frame = tk.Frame(main_frame, bg="white", relief=tk.RIDGE, bd=2)
        tip_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        tip_title = tk.Label(
            tip_frame,
            text="💡 Dica de Saúde",
            font=("Arial", 14, "bold"),
            fg=MAIN_COLOR,
            bg="white"
        )
        tip_title.pack(pady=10)
        
        # Label da dica (será atualizada)
        self.tip_label = tk.Label(
            tip_frame,
            text="",
            font=("Arial", 11),
            fg=TEXT_COLOR,
            bg="white",
            wraplength=450,
            justify=tk.CENTER
        )
        self.tip_label.pack(expand=True, fill=tk.BOTH, padx=20, pady=(0, 20))
        
        # Barra de progresso
        self.progress = ttk.Progressbar(
            main_frame,
            mode='indeterminate',
            style='TProgressbar'
        )
        self.progress.pack(fill=tk.X, pady=(0, 10))
        
        # Label de status
        self.status_label = tk.Label(
            main_frame,
            text="Carregando...",
            font=("Arial", 10),
            fg=TEXT_COLOR,
            bg=BACKGROUND_COLOR
        )
        self.status_label.pack()
        
        # Configurar estilo da barra de progresso
        style = ttk.Style()
        style.configure('TProgressbar', background=MAIN_COLOR)
        
        # Iniciar animações
        self.current_tip_index = 0
        self.show_random_tip()
        self.start_progress()
    
    def show_random_tip(self):
        """Exibe uma dica de saúde aleatória"""
        tip = random.choice(HEALTH_TIPS)
        self.tip_label.config(text=tip)
        
        # Agendar próxima dica em 3 segundos
        self.root.after(3000, self.show_random_tip)
    
    def start_progress(self):
        """Inicia a barra de progresso"""
        self.progress.start(10)
        
        # Simular carregamento por 5 segundos
        threading.Thread(target=self.simulate_loading, daemon=True).start()
    
    def simulate_loading(self):
        """Simula processo de carregamento"""
        statuses = [
            "Inicializando banco de dados...",
            "Carregando medicamentos...",
            "Verificando notificações...",
            "Preparando interface...",
            "Quase pronto..."
        ]
        
        for i, status in enumerate(statuses):
            time.sleep(1)
            self.root.after(0, lambda s=status: self.status_label.config(text=s))
        
        # Finalizar
        time.sleep(1)
        self.root.after(0, self.finish_loading)
    
    def finish_loading(self):
        """Finaliza o carregamento e chama callback"""
        self.progress.stop()
        self.status_label.config(text="Pronto!")
        
        # Esperar um pouco antes de fechar
        self.root.after(500, self.close_splash)
    
    def close_splash(self):
        """Fecha a splash screen"""
        if self.parent_callback:
            self.parent_callback()
        self.root.destroy()
    
    def run(self):
        """Executa a splash screen (apenas se for standalone)"""
        if not self.parent_callback:
            self.root.mainloop()

if __name__ == "__main__":
    splash = SplashScreen()
    splash.run()
