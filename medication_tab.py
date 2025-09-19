import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import threading
import time
import schedule
from database import DatabaseManager, Medication, MedicationLog
from config import MAIN_COLOR, SECONDARY_COLOR, BACKGROUND_COLOR, TEXT_COLOR
from plyer import notification

class MedicationTab:
    def __init__(self, parent, db: DatabaseManager):
        self.parent = parent
        self.db = db
        self.frame = ttk.Frame(parent)
        self.running_schedules = True  # Flag para controlar agendamentos
        self.setup_ui()
        self.load_medications()
        self.load_medication_log()
        self.update_quick_medication_list()
        self.start_medication_scheduler()
    
    def setup_ui(self):
        """Configura a interface da aba de medicações"""
        # Frame principal
        main_frame = tk.Frame(self.frame, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Título
        title = tk.Label(
            main_frame,
            text="💊 Gerenciamento de Medicações",
            font=("Arial", 18, "bold"),
            fg=MAIN_COLOR,
            bg='white'
        )
        title.pack(pady=(0, 20))
        
        # Criar seções
        self.create_add_medication_section(main_frame)
        self.create_medication_list_section(main_frame)
        self.create_quick_log_section(main_frame)
        self.create_medication_log_section(main_frame)
    
    def create_add_medication_section(self, parent):
        """Cria seção para adicionar medicamentos"""
        add_frame = tk.LabelFrame(
            parent,
            text="➕ Adicionar Medicamento",
            font=("Arial", 12, "bold"),
            bg='white',
            fg=MAIN_COLOR,
            padx=10,
            pady=10
        )
        add_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Frame para campos
        fields_frame = tk.Frame(add_frame, bg='white')
        fields_frame.pack(fill=tk.X)
        
        # Linha 1: Nome e Dosagem
        row1 = tk.Frame(fields_frame, bg='white')
        row1.pack(fill=tk.X, pady=5)
        
        tk.Label(row1, text="Nome:", bg='white', font=("Arial", 10)).pack(side=tk.LEFT)
        self.med_name_var = tk.StringVar()
        tk.Entry(row1, textvariable=self.med_name_var, width=20, font=("Arial", 10)).pack(side=tk.LEFT, padx=(5, 20))
        
        tk.Label(row1, text="Dosagem:", bg='white', font=("Arial", 10)).pack(side=tk.LEFT)
        self.med_dosage_var = tk.StringVar()
        tk.Entry(row1, textvariable=self.med_dosage_var, width=15, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        # Linha 2: Frequência e Horário
        row2 = tk.Frame(fields_frame, bg='white')
        row2.pack(fill=tk.X, pady=5)
        
        tk.Label(row2, text="Frequência:", bg='white', font=("Arial", 10)).pack(side=tk.LEFT)
        self.med_frequency_var = tk.StringVar()
        frequency_combo = ttk.Combobox(
            row2,
            textvariable=self.med_frequency_var,
            values=["Uma vez ao dia", "Duas vezes ao dia", "Três vezes ao dia", "De 6 em 6 horas", "De 8 em 8 horas", "Conforme necessário"],
            state='readonly',
            width=18
        )
        frequency_combo.pack(side=tk.LEFT, padx=(5, 20))
        
        tk.Label(row2, text="Horário:", bg='white', font=("Arial", 10)).pack(side=tk.LEFT)
        self.med_time_var = tk.StringVar(value="08:00")
        tk.Entry(row2, textvariable=self.med_time_var, width=10, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        # Linha 3: Anotações
        row3 = tk.Frame(fields_frame, bg='white')
        row3.pack(fill=tk.X, pady=5)
        
        tk.Label(row3, text="Anotações:", bg='white', font=("Arial", 10)).pack(side=tk.LEFT)
        self.med_notes_var = tk.StringVar()
        tk.Entry(row3, textvariable=self.med_notes_var, width=50, font=("Arial", 10)).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Botão adicionar
        add_btn = tk.Button(
            add_frame,
            text="➕ Adicionar Medicamento",
            bg=MAIN_COLOR,
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=5,
            command=self.add_medication
        )
        add_btn.pack(pady=10)
    
    def create_medication_list_section(self, parent):
        """Cria seção de lista de medicamentos"""
        list_frame = tk.LabelFrame(
            parent,
            text="📋 Medicamentos Ativos",
            font=("Arial", 12, "bold"),
            bg='white',
            fg=MAIN_COLOR,
            padx=10,
            pady=10
        )
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Frame para treeview
        tree_frame = tk.Frame(list_frame, bg='white')
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview
        columns = ('ID', 'Nome', 'Dosagem', 'Frequência', 'Horário', 'Status')
        self.med_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=6)
        
        # Configurar colunas
        self.med_tree.heading('ID', text='ID')
        self.med_tree.heading('Nome', text='Nome')
        self.med_tree.heading('Dosagem', text='Dosagem')
        self.med_tree.heading('Frequência', text='Frequência')
        self.med_tree.heading('Horário', text='Horário')
        self.med_tree.heading('Status', text='Status')
        
        self.med_tree.column('ID', width=50, anchor='center')
        self.med_tree.column('Nome', width=120, anchor='w')
        self.med_tree.column('Dosagem', width=100, anchor='center')
        self.med_tree.column('Frequência', width=120, anchor='center')
        self.med_tree.column('Horário', width=80, anchor='center')
        self.med_tree.column('Status', width=80, anchor='center')
        
        # Scrollbar
        med_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.med_tree.yview)
        self.med_tree.configure(yscrollcommand=med_scrollbar.set)
        
        self.med_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        med_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Botões de ação
        actions_frame = tk.Frame(list_frame, bg='white')
        actions_frame.pack(fill=tk.X, pady=(10, 0))
        
        edit_btn = tk.Button(
            actions_frame,
            text="✏️ Editar",
            bg=SECONDARY_COLOR,
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            command=self.edit_medication
        )
        edit_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        toggle_btn = tk.Button(
            actions_frame,
            text="⏸️ Ativar/Desativar",
            bg="#ffc107",
            fg="black",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            command=self.toggle_medication
        )
        toggle_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        delete_btn = tk.Button(
            actions_frame,
            text="🗑️ Excluir",
            bg="#dc3545",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            command=self.delete_medication
        )
        delete_btn.pack(side=tk.LEFT)
    
    def create_quick_log_section(self, parent):
        """Cria seção de registro rápido"""
        quick_frame = tk.LabelFrame(
            parent,
            text="⚡ Registro Rápido",
            font=("Arial", 12, "bold"),
            bg='white',
            fg=MAIN_COLOR,
            padx=10,
            pady=10
        )
        quick_frame.pack(fill=tk.X, pady=(0, 15))
        
        quick_inner = tk.Frame(quick_frame, bg='white')
        quick_inner.pack(fill=tk.X)
        
        tk.Label(quick_inner, text="Medicamento:", bg='white', font=("Arial", 10)).pack(side=tk.LEFT)
        
        self.quick_med_var = tk.StringVar()
        self.quick_med_combo = ttk.Combobox(
            quick_inner,
            textvariable=self.quick_med_var,
            state='readonly',
            width=20
        )
        self.quick_med_combo.pack(side=tk.LEFT, padx=(5, 20))
        
        taken_btn = tk.Button(
            quick_inner,
            text="✅ Tomei",
            bg="#28a745",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            command=lambda: self.quick_log(True)
        )
        taken_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        missed_btn = tk.Button(
            quick_inner,
            text="❌ Perdi",
            bg="#dc3545",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            command=lambda: self.quick_log(False)
        )
        missed_btn.pack(side=tk.LEFT)
        
        # Anotações para registro rápido
        quick_notes_frame = tk.Frame(quick_frame, bg='white')
        quick_notes_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(quick_notes_frame, text="Anotação:", bg='white', font=("Arial", 10)).pack(side=tk.LEFT)
        self.quick_notes_var = tk.StringVar()
        tk.Entry(quick_notes_frame, textvariable=self.quick_notes_var, font=("Arial", 10)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
    
    def create_medication_log_section(self, parent):
        """Cria seção de histórico de medicamentos"""
        log_frame = tk.LabelFrame(
            parent,
            text="📊 Histórico de Medicações",
            font=("Arial", 12, "bold"),
            bg='white',
            fg=MAIN_COLOR,
            padx=10,
            pady=10
        )
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame para treeview do log
        log_tree_frame = tk.Frame(log_frame, bg='white')
        log_tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview do log
        log_columns = ('ID', 'Medicamento', 'Data/Hora', 'Status', 'Anotações')
        self.log_tree = ttk.Treeview(log_tree_frame, columns=log_columns, show='headings', height=8)
        
        # Configurar colunas do log
        self.log_tree.heading('ID', text='ID')
        self.log_tree.heading('Medicamento', text='Medicamento')
        self.log_tree.heading('Data/Hora', text='Data/Hora')
        self.log_tree.heading('Status', text='Status')
        self.log_tree.heading('Anotações', text='Anotações')
        
        self.log_tree.column('ID', width=50, anchor='center')
        self.log_tree.column('Medicamento', width=120, anchor='w')
        self.log_tree.column('Data/Hora', width=130, anchor='center')
        self.log_tree.column('Status', width=80, anchor='center')
        self.log_tree.column('Anotações', width=200, anchor='w')
        
        # Scrollbar do log
        log_scrollbar = ttk.Scrollbar(log_tree_frame, orient=tk.VERTICAL, command=self.log_tree.yview)
        self.log_tree.configure(yscrollcommand=log_scrollbar.set)
        
        self.log_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def add_medication(self):
        """Adiciona um novo medicamento"""
        try:
            name = self.med_name_var.get().strip()
            dosage = self.med_dosage_var.get().strip()
            frequency = self.med_frequency_var.get()
            time_of_day = self.med_time_var.get().strip()
            notes = self.med_notes_var.get().strip()
            
            if not all([name, dosage, frequency, time_of_day]):
                messagebox.showerror("Erro", "Por favor, preencha todos os campos obrigatórios.")
                return
            
            # Validar formato de horário
            try:
                datetime.datetime.strptime(time_of_day, "%H:%M")
            except ValueError:
                messagebox.showerror("Erro", "Formato de horário inválido. Use HH:MM (ex: 08:30).")
                return
            
            # Adicionar ao banco
            self.db.add_medication(name, dosage, frequency, time_of_day, notes)
            
            # Limpar campos
            self.med_name_var.set("")
            self.med_dosage_var.set("")
            self.med_frequency_var.set("")
            self.med_time_var.set("08:00")
            self.med_notes_var.set("")
            
            # Atualizar listas
            self.load_medications()
            self.update_quick_medication_list()
            
            messagebox.showinfo("Sucesso", "Medicamento adicionado com sucesso!")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao adicionar medicamento: {str(e)}")
    
    def edit_medication(self):
        """Edita o medicamento selecionado"""
        selection = self.med_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione um medicamento para editar.")
            return
        
        item = self.med_tree.item(selection[0])
        med_id = item['values'][0]
        
        # Aqui você pode implementar uma janela de edição
        # Por simplicidade, vou mostrar uma mensagem
        messagebox.showinfo("Em Desenvolvimento", "Função de edição em desenvolvimento.")
    
    def toggle_medication(self):
        """Ativa/desativa o medicamento selecionado"""
        selection = self.med_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione um medicamento para ativar/desativar.")
            return
        
        try:
            item = self.med_tree.item(selection[0])
            med_id = item['values'][0]
            current_status = item['values'][5]
            
            new_status = not (current_status == "Ativo")
            self.db.update_medication(med_id, active=new_status)
            
            self.load_medications()
            self.update_quick_medication_list()
            
            status_text = "ativado" if new_status else "desativado"
            messagebox.showinfo("Sucesso", f"Medicamento {status_text} com sucesso!")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao alterar status: {str(e)}")
    
    def delete_medication(self):
        """Exclui o medicamento selecionado"""
        selection = self.med_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione um medicamento para excluir.")
            return
        
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir este medicamento?\nTodos os registros relacionados também serão excluídos."):
            try:
                item = self.med_tree.item(selection[0])
                med_id = item['values'][0]
                
                self.db.delete_medication(med_id)
                self.load_medications()
                self.load_medication_log()
                self.update_quick_medication_list()
                
                messagebox.showinfo("Sucesso", "Medicamento excluído com sucesso!")
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao excluir: {str(e)}")
    
    def quick_log(self, taken: bool):
        """Registra rapidamente se tomou ou perdeu o medicamento"""
        med_name = self.quick_med_var.get()
        if not med_name:
            messagebox.showwarning("Aviso", "Selecione um medicamento.")
            return
        
        try:
            # Encontrar ID do medicamento
            medications = self.db.get_medications(active_only=True)
            med_id = None
            
            for med in medications:
                if med.name == med_name:
                    med_id = med.id
                    break
            
            if med_id is None:
                messagebox.showerror("Erro", "Medicamento não encontrado.")
                return
            
            # Registrar
            notes = self.quick_notes_var.get() if self.quick_notes_var.get() else None
            self.db.add_medication_log(med_id, taken, notes=notes)
            
            # Limpar anotação
            self.quick_notes_var.set("")
            
            # Atualizar log
            self.load_medication_log()
            
            status_text = "tomou" if taken else "perdeu"
            messagebox.showinfo("Sucesso", f"Registrado que você {status_text} o medicamento!")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao registrar: {str(e)}")
    
    def load_medications(self):
        """Carrega medicamentos no treeview"""
        # Limpar treeview
        for item in self.med_tree.get_children():
            self.med_tree.delete(item)
        
        # Carregar medicamentos
        medications = self.db.get_medications(active_only=False)
        
        for med in medications:
            status = "Ativo" if med.active else "Inativo"
            self.med_tree.insert('', 0, values=(
                med.id,
                med.name,
                med.dosage,
                med.frequency,
                med.time_of_day,
                status
            ))
    
    def load_medication_log(self):
        """Carrega histórico de medicamentos"""
        # Limpar treeview
        for item in self.log_tree.get_children():
            self.log_tree.delete(item)
        
        # Carregar logs dos últimos 30 dias
        date_from = (datetime.datetime.now() - datetime.timedelta(days=30)).strftime("%Y-%m-%d 00:00:00")
        logs = self.db.get_medication_logs(date_from=date_from)
        
        # Obter nomes dos medicamentos
        medications = {med.id: med.name for med in self.db.get_medications(active_only=False)}
        
        for log in logs:
            try:
                # Formatear data/hora
                datetime_obj = datetime.datetime.strptime(log.date_time, "%Y-%m-%d %H:%M:%S")
                datetime_formatted = datetime_obj.strftime("%d/%m/%Y %H:%M")
            except:
                datetime_formatted = log.date_time
            
            med_name = medications.get(log.medication_id, "Desconhecido")
            status = "Tomou" if log.taken else "Perdeu"
            
            self.log_tree.insert('', 0, values=(
                log.id,
                med_name,
                datetime_formatted,
                status,
                log.notes or ""
            ))
    
    def update_quick_medication_list(self):
        """Atualiza lista de medicamentos no registro rápido"""
        medications = self.db.get_medications(active_only=True)
        med_names = [med.name for med in medications]
        self.quick_med_combo['values'] = med_names
    
    def start_medication_scheduler(self):
        """Inicia o sistema de agendamento de medicamentos"""
        def scheduler_worker():
            # Configurar agendamentos baseados nos medicamentos ativos
            self.setup_medication_schedules()
            
            while self.running_schedules:
                try:
                    schedule.run_pending()
                    time.sleep(60)  # Verificar a cada minuto
                except Exception as e:
                    print(f"Erro no agendador: {e}")
                    time.sleep(60)
        
        threading.Thread(target=scheduler_worker, daemon=True).start()
    
    def setup_medication_schedules(self):
        """Configura os agendamentos de medicamentos"""
        # Limpar agendamentos existentes
        schedule.clear()
        
        medications = self.db.get_medications(active_only=True)
        
        for med in medications:
            try:
                # Agendar notificação para o horário especificado
                schedule.every().day.at(med.time_of_day).do(
                    self.send_medication_reminder, 
                    med.name, 
                    med.dosage
                )
                
                # Se a frequência for mais de uma vez ao dia, adicionar outros horários
                if "Duas vezes ao dia" in med.frequency:
                    # Adicionar segundo horário (12h depois)
                    time_obj = datetime.datetime.strptime(med.time_of_day, "%H:%M")
                    second_time = (time_obj + datetime.timedelta(hours=12)).strftime("%H:%M")
                    schedule.every().day.at(second_time).do(
                        self.send_medication_reminder, 
                        med.name, 
                        med.dosage
                    )
                elif "Três vezes ao dia" in med.frequency:
                    # Adicionar segundo e terceiro horários (8h de intervalo)
                    time_obj = datetime.datetime.strptime(med.time_of_day, "%H:%M")
                    second_time = (time_obj + datetime.timedelta(hours=8)).strftime("%H:%M")
                    third_time = (time_obj + datetime.timedelta(hours=16)).strftime("%H:%M")
                    schedule.every().day.at(second_time).do(
                        self.send_medication_reminder, 
                        med.name, 
                        med.dosage
                    )
                    schedule.every().day.at(third_time).do(
                        self.send_medication_reminder, 
                        med.name, 
                        med.dosage
                    )
                
            except Exception as e:
                print(f"Erro ao agendar {med.name}: {e}")
    
    def send_medication_reminder(self, med_name, dosage):
        """Envia lembrete de medicamento"""
        try:
            message = f"Hora de tomar: {med_name} - {dosage}"
            notification.notify(
                title="AutoCuidado - Lembrete de Medicamento",
                message=message,
                app_name="AutoCuidado",
                timeout=30
            )
        except Exception as e:
            print(f"Erro ao enviar notificação: {e}")
    
    def refresh(self):
        """Atualiza todos os dados da aba"""
        self.load_medications()
        self.load_medication_log()
        self.update_quick_medication_list()
        self.setup_medication_schedules()  # Reconfigurar agendamentos
    
    def __del__(self):
        """Finaliza o agendador quando a classe é destruída"""
        self.running_schedules = False
