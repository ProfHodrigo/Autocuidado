import traceback
import sys

print("Iniciando debug...")

try:
    print("1. Testando importações básicas...")
    import tkinter as tk
    print("✅ tkinter OK")
    
    from config import APP_NAME
    print("✅ config OK")
    
    from database import DatabaseManager
    print("✅ database OK")
    
    from splash_screen import SplashScreen
    print("✅ splash_screen OK")
    
    print("2. Testando importação das abas...")
    from weight_tab import WeightTab
    print("✅ weight_tab OK")
    
    from medication_tab import MedicationTab
    print("✅ medication_tab OK")
    
    print("3. Testando importação da interface principal...")
    from main_gui import MainApplication
    print("✅ main_gui OK")
    
    print("4. Testando criação da instância...")
    
    # Criar um root temporário para testar
    root = tk.Tk()
    root.withdraw()  # Esconder
    
    db = DatabaseManager()
    print("✅ DatabaseManager criado")
    
    # Testar SplashScreen com callback simples
    def test_callback():
        print("Callback do splash executado!")
        root.quit()
    
    print("5. Testando SplashScreen...")
    splash = SplashScreen(test_callback)
    
    print("✅ Splash screen deve aparecer agora...")
    
except Exception as e:
    print(f"❌ ERRO: {e}")
    print("Detalhes do erro:")
    traceback.print_exc()
