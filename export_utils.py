import pandas as pd
from datetime import datetime
from database import DatabaseManager
from typing import Dict
import os


class DataExporter:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def export_to_excel(self, file_path: str) -> bool:
        """Exporta todos os dados para Excel"""
        try:
            data_frames = self._prepare_data_frames()

            if not data_frames:
                return False

            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                for sheet_name, df in data_frames.items():
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
                    self._auto_adjust_columns(writer.sheets[sheet_name], df)

            return True

        except Exception as e:
            print(f"Erro na exportação: {e}")
            return False

    def _prepare_data_frames(self) -> Dict[str, pd.DataFrame]:
        """Prepara os DataFrames para exportação"""
        data_frames = {}

        # Dados de peso
        weight_data = self._get_weight_data()
        if not weight_data.empty:
            data_frames['Monitoramento_Peso'] = weight_data

        # Dados de medicamentos
        med_data = self._get_medication_data()
        if not med_data.empty:
            data_frames['Medicamentos_Cadastrados'] = med_data

        # Histórico de medicamentos
        log_data = self._get_medication_log_data()
        if not log_data.empty:
            data_frames['Historico_Medicamentos'] = log_data

        # Resumo estatístico
        summary_data = self._get_summary_data()
        if not summary_data.empty:
            data_frames['Resumo_Estatistico'] = summary_data

        return data_frames

    def _get_weight_data(self) -> pd.DataFrame:
        """Prepara dados de peso"""
        entries = self.db.get_all_weight_entries()
        if not entries:
            return pd.DataFrame()

        data = []
        for entry in entries:
            data.append({
                'Data': entry.date,
                'Peso_kg': entry.weight,
                'Anotacoes': entry.notes or ''
            })

        return pd.DataFrame(data)

    def _get_medication_data(self) -> pd.DataFrame:
        """Prepara dados de medicamentos"""
        medications = self.db.get_medications(active_only=False)
        if not medications:
            return pd.DataFrame()

        data = []
        for med in medications:
            data.append({
                'Nome_Medicamento': med.name,
                'Dosagem': med.dosage,
                'Frequencia': med.frequency,
                'Horario_Principal': med.time_of_day,
                'Status': 'Ativo' if med.active else 'Inativo',
                'Anotacoes': med.notes or ''
            })

        return pd.DataFrame(data)

    def _get_medication_log_data(self) -> pd.DataFrame:
        """Prepara dados do histórico de medicamentos"""
        # Últimos 90 dias
        date_from = (datetime.now() - pd.Timedelta(days=90)).strftime("%Y-%m-%d 00:00:00")
        logs = self.db.get_all_medication_logs(date_from=date_from)
        medications = self.db.get_medications(active_only=False)

        if not logs:
            return pd.DataFrame()

        med_names = {med.id: med.name for med in medications}

        data = []
        for log in logs:
            try:
                dt = datetime.strptime(log.date_time, "%Y-%m-%d %H:%M:%S")
                date_str = dt.strftime("%d/%m/%Y")
                time_str = dt.strftime("%H:%M")
            except:
                date_str = log.date_time
                time_str = ""

            data.append({
                'Medicamento': med_names.get(log.medication_id, "Desconhecido"),
                'Data': date_str,
                'Hora': time_str,
                'Status': 'Tomou' if log.taken else 'Perdeu',
                'Anotacoes': log.notes or ''
            })

        return pd.DataFrame(data)

    def _get_summary_data(self) -> pd.DataFrame:
        """Prepara dados resumidos"""
        summary_data = []

        # Estatísticas de peso
        weight_entries = self.db.get_weight_entries(limit=30)  # Últimos 30 registros
        if weight_entries:
            weights = [entry.weight for entry in weight_entries]
            summary_data.extend([
                {'Metrica': 'Total_Registros_Peso', 'Valor': len(weight_entries)},
                {'Metrica': 'Peso_Medio_kg', 'Valor': sum(weights) / len(weights)},
                {'Metrica': 'Peso_Minimo_kg', 'Valor': min(weights)},
                {'Metrica': 'Peso_Maximo_kg', 'Valor': max(weights)}
            ])

        # Estatísticas de medicamentos
        medications = self.db.get_medications(active_only=True)
        if medications:
            summary_data.extend([
                {'Metrica': 'Medicamentos_Ativos', 'Valor': len(medications)},
                {'Metrica': 'Lembretes_Ativos', 'Valor': sum(1 for med in medications if med.active)}
            ])

        return pd.DataFrame(summary_data)

    def _auto_adjust_columns(self, worksheet, dataframe):
        """Ajusta automaticamente a largura das colunas"""
        for idx, col in enumerate(dataframe.columns):
            max_len = max(
                dataframe[col].astype(str).str.len().max(),
                len(col)
            ) + 2
            worksheet.column_dimensions[chr(65 + idx)].width = min(max_len, 50)