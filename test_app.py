#!/usr/bin/env python3
"""
Script de teste para o AutoCuidado
Verifica se todas as funcionalidades básicas estão funcionando
"""

import sys
import os
from pathlib import Path

# Adicionar o diretório atual ao path
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

def test_imports():
    """Testa se todas as importações estão funcionando"""
    print("Testando importações...")
    
    try:
        import tkinter as tk
        print("✅ tkinter - OK")
    except ImportError as e:
        print(f"❌ tkinter - ERRO: {e}")
        return False
    
    try:
        import matplotlib
        matplotlib.use('TkAgg')
        import matplotlib.pyplot as plt
        print("✅ matplotlib - OK")
    except ImportError as e:
        print(f"❌ matplotlib - ERRO: {e}")
        return False
    
    try:
        from plyer import notification
        print("✅ plyer - OK")
    except ImportError as e:
        print(f"❌ plyer - ERRO: {e}")
        return False
    
    try:
        import schedule
        print("✅ schedule - OK")
    except ImportError as e:
        print(f"❌ schedule - ERRO: {e}")
        return False
    
    # Testar importações do projeto
    try:
        from config import APP_NAME, HEALTH_TIPS
        print("✅ config - OK")
    except ImportError as e:
        print(f"❌ config - ERRO: {e}")
        return False
    
    try:
        from database import DatabaseManager
        print("✅ database - OK")
    except ImportError as e:
        print(f"❌ database - ERRO: {e}")
        return False
    
    try:
        from splash_screen import SplashScreen
        print("✅ splash_screen - OK")
    except ImportError as e:
        print(f"❌ splash_screen - ERRO: {e}")
        return False
    
    return True

def test_database():
    """Testa funcionalidades do banco de dados"""
    print("\nTestando banco de dados...")
    
    try:
        from database import DatabaseManager
        
        # Criar instância do banco
        db = DatabaseManager()
        print("✅ Banco de dados inicializado")
        
        # Testar adição de peso
        weight_id = db.add_weight_entry(70.5, notes="Teste de peso")
        print(f"✅ Peso adicionado (ID: {weight_id})")
        
        # Testar recuperação de peso
        entries = db.get_weight_entries(limit=1)
        if entries:
            print(f"✅ Peso recuperado: {entries[0].weight}kg")
        
        # Testar adição de medicamento
        med_id = db.add_medication("Vitamina D", "1000 UI", "Uma vez ao dia", "08:00", "Teste")
        print(f"✅ Medicamento adicionado (ID: {med_id})")
        
        # Testar recuperação de medicamentos
        medications = db.get_medications()
        if medications:
            print(f"✅ Medicamento recuperado: {medications[0].name}")
        
        # Testar log de medicamento
        log_id = db.add_medication_log(med_id, True, notes="Teste de log")
        print(f"✅ Log de medicamento adicionado (ID: {log_id})")
        
        # Testar configurações
        db.set_setting("test_key", "test_value")
        value = db.get_setting("test_key")
        if value == "test_value":
            print("✅ Configurações funcionando")
        
        print("✅ Todos os testes de banco passaram!")
        return True
        
    except Exception as e:
        print(f"❌ Erro no teste de banco: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_gui_basic():
    """Testa funcionalidades básicas da GUI"""
    print("\nTestando interface gráfica básica...")
    
    try:
        import tkinter as tk
        
        # Testar criação de janela
        root = tk.Tk()
        root.title("Teste AutoCuidado")
        root.geometry("300x200")
        
        label = tk.Label(root, text="Teste de interface gráfica")
        label.pack(expand=True)
        
        # Fechar automaticamente após um tempo
        root.after(2000, root.destroy)
        
        print("✅ Janela de teste criada (fechará em 2 segundos)")
        root.mainloop()
        
        print("✅ Interface gráfica básica funcionando")
        return True
        
    except Exception as e:
        print(f"❌ Erro no teste de GUI: {e}")
        return False

def test_notifications():
    """Testa sistema de notificações"""
    print("\nTestando notificações...")
    
    try:
        from plyer import notification
        
        notification.notify(
            title="AutoCuidado - Teste",
            message="Sistema de notificações funcionando!",
            app_name="AutoCuidado",
            timeout=5
        )
        
        print("✅ Notificação de teste enviada")
        return True
        
    except Exception as e:
        print(f"❌ Erro no teste de notificação: {e}")
        return False

def main():
    """Função principal do teste"""
    print("=" * 50)
    print("AUTOTESTE DO AUTOCUIDADO")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 4
    
    # Teste 1: Importações
    if test_imports():
        tests_passed += 1
    
    # Teste 2: Banco de dados
    if test_database():
        tests_passed += 1
    
    # Teste 3: Interface gráfica
    if test_gui_basic():
        tests_passed += 1
    
    # Teste 4: Notificações
    if test_notifications():
        tests_passed += 1
    
    print("\n" + "=" * 50)
    print(f"RESULTADO DOS TESTES: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("🎉 Todos os testes passaram! O aplicativo está pronto para uso.")
        print("\nPara executar o aplicativo completo:")
        print("python main.py")
    else:
        print("⚠️ Alguns testes falharam. Verifique as dependências e configurações.")
        if tests_passed < total_tests:
            print("\nTente instalar as dependências:")
            print("pip install -r requirements.txt")
    
    print("=" * 50)
    
    return 0 if tests_passed == total_tests else 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\nTeste interrompido pelo usuário.")
        sys.exit(0)
    except Exception as e:
        print(f"\nErro durante testes: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
