import tkinter as tk
from tkinter import ttk
import threading
from database import DatabaseManager
from weight_tab import WeightTab
from medication_tab import MedicationTab
from splash_screen import SplashScreen
from config import APP_NAME, MAIN_COLOR, BACKGROUND_COLOR, TEXT_COLOR

class MainApplication:
    def __init__(self):
        self.db = DatabaseManager()
        
        # Criar aplicação principal diretamente
        self.create_main_window()
    
    def create_main_window(self):
        """Cria a janela principal da aplicação"""
        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.geometry("900x700")
        self.root.configure(bg=BACKGROUND_COLOR)
        self.root.minsize(800, 600)
        
        # Centralizar janela
        self.center_window()
        
        # Configurar estilo
        self.setup_styles()
        
        # Criar menu
        self.create_menu()
        
        # Criar toolbar
        self.create_toolbar()
        
        # Criar notebook (abas)
        self.create_notebook()
        
        # Criar status bar
        self.create_status_bar()
        
        # Iniciar thread para verificações periódicas
        self.start_background_tasks()
        
        # Mostrar janela
        self.root.deiconify()
        self.root.mainloop()
    
    def center_window(self):
        """Centraliza a janela na tela"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def setup_styles(self):
        """Configura os estilos da aplicação"""
        style = ttk.Style()
        
        # Estilo para notebook
        style.configure('TNotebook', background=BACKGROUND_COLOR)
        style.configure('TNotebook.Tab', padding=[20, 10])
        
        # Estilo para frames
        style.configure('Card.TFrame', background='white', relief='raised')
    
    def create_menu(self):
        """Cria a barra de menu"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menu Arquivo
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Arquivo", menu=file_menu)
        file_menu.add_command(label="Exportar Dados", command=self.export_data)
        file_menu.add_command(label="Importar Dados", command=self.import_data)
        file_menu.add_separator()
        file_menu.add_command(label="Sair", command=self.root.quit)
        
        # Menu Configurações
        config_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Configurações", menu=config_menu)
        config_menu.add_command(label="Preferências", command=self.show_preferences)
        config_menu.add_command(label="Notificações", command=self.show_notification_settings)
        
        # Menu Ajuda
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ajuda", menu=help_menu)
        help_menu.add_command(label="Manual do Usuário", command=self.show_help)
        help_menu.add_command(label="Sobre", command=self.show_about)
    
    def create_toolbar(self):
        """Cria a barra de ferramentas"""
        toolbar = tk.Frame(self.root, bg=BACKGROUND_COLOR, pady=5)
        toolbar.pack(fill=tk.X)
        
        # Botão de atualização
        refresh_btn = tk.Button(
            toolbar,
            text="🔄 Atualizar",
            bg=MAIN_COLOR,
            fg="white",
            relief=tk.FLAT,
            padx=15,
            command=self.refresh_all_tabs
        )
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Indicador de status das notificações
        self.notification_status = tk.Label(
            toolbar,
            text="🔔 Notificações ativas",
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 10)
        )
        self.notification_status.pack(side=tk.RIGHT, padx=5)
    
    def create_notebook(self):
        """Cria o sistema de abas"""
        # Frame para notebook
        notebook_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        notebook_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Notebook
        self.notebook = ttk.Notebook(notebook_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Aba de peso
        self.weight_tab = WeightTab(self.notebook, self.db)
        self.notebook.add(self.weight_tab.frame, text="⚖️  Monitoramento de Peso")
        
        # Aba de medicações
        self.medication_tab = MedicationTab(self.notebook, self.db)
        self.notebook.add(self.medication_tab.frame, text="💊  Medicações")
        
        # Aba de relatórios
        self.create_reports_tab()
        
        # Aba de configurações
        self.create_settings_tab()
    
    def create_reports_tab(self):
        """Cria a aba de relatórios"""
        reports_frame = ttk.Frame(self.notebook)
        
        title = tk.Label(
            reports_frame,
            text="📊 Relatórios e Estatísticas",
            font=("Arial", 16, "bold"),
            fg=MAIN_COLOR,
            bg='white'
        )
        title.pack(pady=20)
        
        # Placeholder para relatórios
        placeholder = tk.Label(
            reports_frame,
            text="Em desenvolvimento...\nAqui você poderá visualizar relatórios detalhados\nsobre seu progresso de saúde.",
            font=("Arial", 12),
            fg=TEXT_COLOR,
            bg='white',
            justify=tk.CENTER
        )
        placeholder.pack(expand=True)
        
        self.notebook.add(reports_frame, text="📊  Relatórios")
    
    def create_settings_tab(self):
        """Cria a aba de configurações"""
        settings_frame = ttk.Frame(self.notebook)
        
        title = tk.Label(
            settings_frame,
            text="⚙️ Configurações",
            font=("Arial", 16, "bold"),
            fg=MAIN_COLOR,
            bg='white'
        )
        title.pack(pady=20)
        
        # Frame principal de configurações
        main_config_frame = tk.Frame(settings_frame, bg='white')
        main_config_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Configurações de notificação
        notif_frame = tk.LabelFrame(
            main_config_frame,
            text="Notificações",
            font=("Arial", 12, "bold"),
            bg='white',
            fg=MAIN_COLOR
        )
        notif_frame.pack(fill=tk.X, pady=10)
        
        self.notifications_enabled = tk.BooleanVar(value=True)
        tk.Checkbutton(
            notif_frame,
            text="Ativar notificações do sistema",
            variable=self.notifications_enabled,
            bg='white',
            font=("Arial", 10)
        ).pack(anchor='w', padx=10, pady=5)
        
        self.sound_enabled = tk.BooleanVar(value=True)
        tk.Checkbutton(
            notif_frame,
            text="Som nas notificações",
            variable=self.sound_enabled,
            bg='white',
            font=("Arial", 10)
        ).pack(anchor='w', padx=10, pady=5)
        
        # Configurações de peso
        weight_frame = tk.LabelFrame(
            main_config_frame,
            text="Monitoramento de Peso",
            font=("Arial", 12, "bold"),
            bg='white',
            fg=MAIN_COLOR
        )
        weight_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            weight_frame,
            text="Dia do mês para lembrete de pesagem:",
            bg='white',
            font=("Arial", 10)
        ).pack(anchor='w', padx=10, pady=5)
        
        self.weight_reminder_day = tk.StringVar(value="1")
        day_combo = ttk.Combobox(
            weight_frame,
            textvariable=self.weight_reminder_day,
            values=[str(i) for i in range(1, 32)],
            state='readonly',
            width=10
        )
        day_combo.pack(anchor='w', padx=10, pady=5)
        
        # Botão salvar
        save_btn = tk.Button(
            main_config_frame,
            text="💾 Salvar Configurações",
            bg=MAIN_COLOR,
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            command=self.save_settings
        )
        save_btn.pack(pady=20)
        
        self.notebook.add(settings_frame, text="⚙️  Configurações")
    
    def create_status_bar(self):
        """Cria a barra de status"""
        self.status_bar = tk.Frame(self.root, bg=MAIN_COLOR, height=25)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(
            self.status_bar,
            text="Pronto",
            bg=MAIN_COLOR,
            fg="white",
            font=("Arial", 9)
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Data/hora atual
        self.datetime_label = tk.Label(
            self.status_bar,
            text="",
            bg=MAIN_COLOR,
            fg="white",
            font=("Arial", 9)
        )
        self.datetime_label.pack(side=tk.RIGHT, padx=10)
        
        self.update_datetime()
    
    def update_datetime(self):
        """Atualiza data/hora na status bar"""
        import datetime
        now = datetime.datetime.now()
        self.datetime_label.config(text=now.strftime("%d/%m/%Y - %H:%M:%S"))
        self.root.after(1000, self.update_datetime)
    
    def start_background_tasks(self):
        """Inicia tarefas em background"""
        def background_worker():
            # Aqui você pode adicionar verificações periódicas
            # como notificações de medicamentos, lembretes de peso, etc.
            pass
        
        threading.Thread(target=background_worker, daemon=True).start()
    
    def refresh_all_tabs(self):
        """Atualiza todas as abas"""
        self.status_label.config(text="Atualizando...")
        try:
            if hasattr(self.weight_tab, 'refresh'):
                self.weight_tab.refresh()
            if hasattr(self.medication_tab, 'refresh'):
                self.medication_tab.refresh()
            self.status_label.config(text="Atualizado com sucesso")
        except Exception as e:
            self.status_label.config(text=f"Erro na atualização: {str(e)}")
    
    def save_settings(self):
        """Salva as configurações"""
        try:
            self.db.set_setting('notifications_enabled', str(self.notifications_enabled.get()))
            self.db.set_setting('sound_enabled', str(self.sound_enabled.get()))
            self.db.set_setting('weight_reminder_day', self.weight_reminder_day.get())
            self.status_label.config(text="Configurações salvas")
        except Exception as e:
            self.status_label.config(text=f"Erro ao salvar: {str(e)}")
    
    def export_data(self):
        """Exporta dados (placeholder)"""
        self.status_label.config(text="Função de exportação em desenvolvimento")
    
    def import_data(self):
        """Importa dados (placeholder)"""
        self.status_label.config(text="Função de importação em desenvolvimento")
    
    def show_preferences(self):
        """Mostra preferências (placeholder)"""
        self.notebook.select(3)  # Seleciona aba de configurações
    
    def show_notification_settings(self):
        """Mostra configurações de notificação (placeholder)"""
        self.notebook.select(3)  # Seleciona aba de configurações
    
    def show_help(self):
        """Mostra ajuda (placeholder)"""
        help_window = tk.Toplevel(self.root)
        help_window.title("Ajuda - AutoCuidado")
        help_window.geometry("600x400")
        
        text = tk.Text(help_window, wrap=tk.WORD, padx=20, pady=20)
        text.pack(fill=tk.BOTH, expand=True)
        
        help_content = """
AutoCuidado - Manual do Usuário

MONITORAMENTO DE PESO:
- Registre seu peso regularmente
- Visualize seu progresso em gráficos
- Receba lembretes mensais para se pesar

MEDICAÇÕES:
- Adicione seus medicamentos
- Configure horários de alarme
- Registre quando tomou cada medicamento
- Adicione anotações importantes

DICAS:
- As dicas de saúde aparecem durante o carregamento
- Configure lembretes personalizados
- Exporte seus dados para backup

Para mais informações, entre em contato com o desenvolvedor.
        """
        
        text.insert(tk.END, help_content)
        text.config(state=tk.DISABLED)
    
    def show_about(self):
        """Mostra informações sobre o aplicativo"""
        about_window = tk.Toplevel(self.root)
        about_window.title("Sobre - AutoCuidado")
        about_window.geometry("400x300")
        about_window.configure(bg='white')
        
        tk.Label(
            about_window,
            text="🏥 AutoCuidado",
            font=("Arial", 20, "bold"),
            fg=MAIN_COLOR,
            bg='white'
        ).pack(pady=20)
        
        tk.Label(
            about_window,
            text="Monitor de Saúde Pessoal\nVersão 1.0.0",
            font=("Arial", 12),
            fg=TEXT_COLOR,
            bg='white',
            justify=tk.CENTER
        ).pack(pady=10)
        
        tk.Label(
            about_window,
            text="Desenvolvido para ajudar você a\nmonitorar sua saúde e bem-estar.",
            font=("Arial", 10),
            fg=TEXT_COLOR,
            bg='white',
            justify=tk.CENTER
        ).pack(pady=20)
        
        tk.Button(
            about_window,
            text="OK",
            command=about_window.destroy,
            bg=MAIN_COLOR,
            fg="white",
            relief=tk.FLAT,
            padx=20
        ).pack(pady=20)

    def export_data(self):
        """Exporta dados para Excel"""
        try:
            from tkinter import filedialog
            from export_utils import DataExporter

            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[
                    ("Arquivo Excel", "*.xlsx"),
                    ("Arquivo CSV", "*.csv"),
                    ("Todos os arquivos", "*.*")
                ],
                title="Salvar dados de saúde como"
            )

            if not file_path:
                return

            self.status_label.config(text="Exportando dados...")
            self.root.update()

            exporter = DataExporter(self.db)
            success = exporter.export_to_excel(file_path)

            if success:
                self.status_label.config(text="Dados exportados com sucesso!")
                messagebox.showinfo(
                    "Exportação Concluída",
                    f"Dados exportados com sucesso para:\n{file_path}\n\n"
                    "O arquivo contém:\n"
                    "• Monitoramento de peso\n"
                    "• Medicamentos cadastrados\n"
                    "• Histórico de medicamentos\n"
                    "• Resumo estatístico"
                )
            else:
                self.status_label.config(text="Erro na exportação")
                messagebox.showerror("Erro", "Não foi possível exportar os dados.")

        except ImportError as e:
            messagebox.showerror(
                "Erro de Dependência",
                f"Bibliotecas necessárias não encontradas:\n{str(e)}\n\n"
                "Instale com: pip install pandas openpyxl"
            )
        except Exception as e:
            self.status_label.config(text=f"Erro na exportação: {str(e)}")
            messagebox.showerror("Erro", f"Erro ao exportar dados: {str(e)}")

if __name__ == "__main__":
    app = MainApplication()
