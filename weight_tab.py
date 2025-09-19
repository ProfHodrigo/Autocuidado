import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import datetime
from database import DatabaseManager, WeightEntry
from config import MAIN_COLOR, SECONDARY_COLOR, BACKGROUND_COLOR, TEXT_COLOR
import threading
from plyer import notification

class WeightTab:
    def __init__(self, parent, db: DatabaseManager):
        self.parent = parent
        self.db = db
        self.frame = ttk.Frame(parent)
        self.setup_ui()
        self.load_data()
        self.check_monthly_reminder()
    
    def setup_ui(self):
        """Configura a interface da aba de peso"""
        # Frame principal
        main_frame = tk.Frame(self.frame, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Título
        title = tk.Label(
            main_frame,
            text="⚖️ Monitoramento de Peso",
            font=("Arial", 18, "bold"),
            fg=MAIN_COLOR,
            bg='white'
        )
        title.pack(pady=(0, 20))
        
        # Frame para entrada de dados
        self.create_input_section(main_frame)
        
        # Frame para lista de entradas
        self.create_entries_section(main_frame)
        
        # Frame para gráfico
        self.create_chart_section(main_frame)
    
    def create_input_section(self, parent):
        """Cria seção de entrada de dados"""
        input_frame = tk.LabelFrame(
            parent,
            text="📝 Registrar Peso",
            font=("Arial", 12, "bold"),
            bg='white',
            fg=MAIN_COLOR,
            padx=10,
            pady=10
        )
        input_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Frame interno para organizar campos
        fields_frame = tk.Frame(input_frame, bg='white')
        fields_frame.pack(fill=tk.X)
        
        # Campo data
        tk.Label(fields_frame, text="Data:", bg='white', font=("Arial", 10)).grid(row=0, column=0, sticky='w', padx=(0, 10))
        self.date_var = tk.StringVar(value=datetime.date.today().strftime("%d/%m/%Y"))
        date_entry = tk.Entry(fields_frame, textvariable=self.date_var, width=12, font=("Arial", 10))
        date_entry.grid(row=0, column=1, padx=(0, 20), pady=5)
        
        # Campo peso
        tk.Label(fields_frame, text="Peso (kg):", bg='white', font=("Arial", 10)).grid(row=0, column=2, sticky='w', padx=(0, 10))
        self.weight_var = tk.StringVar()
        weight_entry = tk.Entry(fields_frame, textvariable=self.weight_var, width=10, font=("Arial", 10))
        weight_entry.grid(row=0, column=3, padx=(0, 20), pady=5)
        
        # Botão adicionar
        add_btn = tk.Button(
            fields_frame,
            text="➕ Adicionar",
            bg=MAIN_COLOR,
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            command=self.add_weight_entry
        )
        add_btn.grid(row=0, column=4, pady=5)
        
        # Campo anotações
        tk.Label(input_frame, text="Anotações (opcional):", bg='white', font=("Arial", 10)).pack(anchor='w', pady=(10, 5))
        self.notes_var = tk.StringVar()
        notes_entry = tk.Entry(input_frame, textvariable=self.notes_var, font=("Arial", 10))
        notes_entry.pack(fill=tk.X, pady=(0, 10))
    
    def create_entries_section(self, parent):
        """Cria seção de listagem de entradas"""
        entries_frame = tk.LabelFrame(
            parent,
            text="📋 Histórico de Peso",
            font=("Arial", 12, "bold"),
            bg='white',
            fg=MAIN_COLOR,
            padx=10,
            pady=10
        )
        entries_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Frame para treeview e scrollbar
        tree_frame = tk.Frame(entries_frame, bg='white')
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview para mostrar entradas
        columns = ('ID', 'Data', 'Peso', 'Anotações')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=8)
        
        # Configurar colunas
        self.tree.heading('ID', text='ID')
        self.tree.heading('Data', text='Data')
        self.tree.heading('Peso', text='Peso (kg)')
        self.tree.heading('Anotações', text='Anotações')
        
        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Data', width=100, anchor='center')
        self.tree.column('Peso', width=100, anchor='center')
        self.tree.column('Anotações', width=300, anchor='w')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Botões de ação
        actions_frame = tk.Frame(entries_frame, bg='white')
        actions_frame.pack(fill=tk.X, pady=(10, 0))
        
        delete_btn = tk.Button(
            actions_frame,
            text="🗑️ Excluir Selecionado",
            bg="#dc3545",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            command=self.delete_selected_entry
        )
        delete_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        refresh_btn = tk.Button(
            actions_frame,
            text="🔄 Atualizar",
            bg=SECONDARY_COLOR,
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            command=self.load_data
        )
        refresh_btn.pack(side=tk.LEFT)
    
    def create_chart_section(self, parent):
        """Cria seção do gráfico de progresso"""
        chart_frame = tk.LabelFrame(
            parent,
            text="📊 Gráfico de Progresso",
            font=("Arial", 12, "bold"),
            bg='white',
            fg=MAIN_COLOR,
            padx=10,
            pady=10
        )
        chart_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configurar matplotlib para tema claro
        plt.style.use('default')
        
        # Criar figura
        self.fig, self.ax = plt.subplots(figsize=(10, 4), facecolor='white')
        self.ax.set_facecolor('white')
        
        # Canvas para matplotlib
        self.canvas = FigureCanvasTkAgg(self.fig, chart_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Toolbar do matplotlib
        toolbar_frame = tk.Frame(chart_frame, bg='white')
        toolbar_frame.pack(fill=tk.X)
        
        update_chart_btn = tk.Button(
            toolbar_frame,
            text="📈 Atualizar Gráfico",
            bg=MAIN_COLOR,
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            command=self.update_chart
        )
        update_chart_btn.pack(side=tk.LEFT, pady=5)
    
    def add_weight_entry(self):
        """Adiciona uma nova entrada de peso"""
        try:
            # Validar dados
            weight_str = self.weight_var.get().replace(',', '.')
            if not weight_str:
                messagebox.showerror("Erro", "Por favor, digite o peso.")
                return
            
            weight = float(weight_str)
            if weight <= 0 or weight > 500:
                messagebox.showerror("Erro", "Por favor, digite um peso válido (entre 0.1 e 500 kg).")
                return
            
            # Converter data
            date_str = self.date_var.get()
            try:
                date_obj = datetime.datetime.strptime(date_str, "%d/%m/%Y")
                date_formatted = date_obj.strftime("%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Erro", "Formato de data inválido. Use dd/mm/aaaa.")
                return
            
            # Adicionar ao banco
            notes = self.notes_var.get() if self.notes_var.get() else None
            entry_id = self.db.add_weight_entry(weight, date_formatted, notes)
            
            # Limpar campos
            self.weight_var.set("")
            self.notes_var.set("")
            self.date_var.set(datetime.date.today().strftime("%d/%m/%Y"))
            
            # Atualizar interface
            self.load_data()
            self.update_chart()
            
            messagebox.showinfo("Sucesso", "Peso registrado com sucesso!")
            
        except ValueError:
            messagebox.showerror("Erro", "Por favor, digite um peso válido.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {str(e)}")
    
    def delete_selected_entry(self):
        """Exclui a entrada selecionada"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma entrada para excluir.")
            return
        
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir esta entrada?"):
            try:
                item = self.tree.item(selection[0])
                entry_id = item['values'][0]
                
                self.db.delete_weight_entry(entry_id)
                self.load_data()
                self.update_chart()
                
                messagebox.showinfo("Sucesso", "Entrada excluída com sucesso!")
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao excluir: {str(e)}")
    
    def load_data(self):
        """Carrega os dados no treeview"""
        # Limpar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Carregar entradas
        entries = self.db.get_weight_entries(limit=50)  # Últimas 50 entradas
        
        for entry in entries:
            # Converter data para formato brasileiro
            try:
                date_obj = datetime.datetime.strptime(entry.date, "%Y-%m-%d")
                date_br = date_obj.strftime("%d/%m/%Y")
            except:
                date_br = entry.date
            
            self.tree.insert('', 0, values=(
                entry.id,
                date_br,
                f"{entry.weight:.1f}",
                entry.notes or ""
            ))
    
    def update_chart(self):
        """Atualiza o gráfico de progresso"""
        self.ax.clear()
        
        # Obter dados
        entries = self.db.get_weight_entries(limit=30)  # Últimas 30 entradas
        
        if not entries:
            self.ax.text(0.5, 0.5, 'Nenhum dado disponível\nAdicione algumas medições de peso',
                        ha='center', va='center', transform=self.ax.transAxes,
                        fontsize=12, color='gray')
            self.canvas.draw()
            return
        
        # Reverter ordem para mostrar cronologicamente
        entries.reverse()
        
        # Preparar dados
        dates = []
        weights = []
        
        for entry in entries:
            try:
                date_obj = datetime.datetime.strptime(entry.date, "%Y-%m-%d")
                dates.append(date_obj)
                weights.append(entry.weight)
            except:
                continue
        
        if not dates:
            self.ax.text(0.5, 0.5, 'Erro ao processar dados\nVerifique o formato das datas',
                        ha='center', va='center', transform=self.ax.transAxes,
                        fontsize=12, color='red')
            self.canvas.draw()
            return
        
        # Plotar linha
        self.ax.plot(dates, weights, marker='o', linewidth=2, markersize=6, 
                    color=MAIN_COLOR, markerfacecolor=SECONDARY_COLOR, markeredgecolor=MAIN_COLOR)
        
        # Configurar gráfico
        self.ax.set_title('Evolução do Peso', fontsize=14, fontweight='bold', color=MAIN_COLOR)
        self.ax.set_xlabel('Data', fontsize=12)
        self.ax.set_ylabel('Peso (kg)', fontsize=12)
        self.ax.grid(True, alpha=0.3)
        
        # Formatação do eixo X
        self.fig.autofmt_xdate()
        
        # Mostrar tendência
        if len(weights) >= 2:
            weight_change = weights[-1] - weights[0]
            if weight_change > 0:
                trend_text = f"↗ +{weight_change:.1f} kg"
                trend_color = 'red'
            elif weight_change < 0:
                trend_text = f"↙ {weight_change:.1f} kg"
                trend_color = 'green'
            else:
                trend_text = "→ Sem mudança"
                trend_color = 'blue'
            
            self.ax.text(0.02, 0.98, f"Tendência: {trend_text}", 
                        transform=self.ax.transAxes, fontsize=10, 
                        verticalalignment='top', color=trend_color,
                        bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        # Ajustar layout
        self.fig.tight_layout()
        self.canvas.draw()
    
    def check_monthly_reminder(self):
        """Verifica se deve mostrar lembrete mensal"""
        def check_reminder():
            try:
                # Obter última entrada
                entries = self.db.get_weight_entries(limit=1)
                
                if not entries:
                    # Se não tem nenhuma entrada, mostrar lembrete
                    self.show_weight_reminder("Que tal começar monitorando seu peso?")
                    return
                
                last_entry_date = datetime.datetime.strptime(entries[0].date, "%Y-%m-%d").date()
                today = datetime.date.today()
                
                # Verificar se passou um mês
                days_diff = (today - last_entry_date).days
                
                if days_diff >= 30:  # Um mês
                    self.show_weight_reminder("Já faz mais de um mês desde sua última pesagem!")
                elif today.day == 1 and days_diff >= 7:  # Primeiro dia do mês e pelo menos uma semana
                    self.show_weight_reminder("Lembrete mensal: hora de se pesar!")
                
            except Exception as e:
                print(f"Erro ao verificar lembrete: {e}")
        
        # Executar verificação em thread separada para não bloquear UI
        threading.Thread(target=check_reminder, daemon=True).start()
    
    def show_weight_reminder(self, message):
        """Mostra notificação de lembrete de peso"""
        try:
            notification.notify(
                title="AutoCuidado - Lembrete de Peso",
                message=message,
                app_name="AutoCuidado",
                timeout=10
            )
        except:
            # Se falhar a notificação do sistema, mostrar messagebox
            messagebox.showinfo("Lembrete de Peso", message)
    
    def refresh(self):
        """Atualiza todos os dados da aba"""
        self.load_data()
        self.update_chart()
