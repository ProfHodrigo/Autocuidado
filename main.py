#!/usr/bin/env python3
"""
AutoCuidado - Monitor de Saúde Pessoal
Aplicativo para monitoramento de peso e gerenciamento de medicações

Autor: Sistema AutoCuidado
Versão: 1.0.0
"""

import sys
import os
import traceback
from pathlib import Path

# Adicionar o diretório atual ao path para importações
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

try:
    # Importações principais
    import tkinter as tk
    from tkinter import messagebox
    
    # Verificar se todas as dependências estão disponíveis
    missing_modules = []
    
    try:
        import matplotlib
        matplotlib.use('TkAgg')  # Configurar backend antes de importar pyplot
        import matplotlib.pyplot as plt
    except ImportError:
        missing_modules.append("matplotlib")
    
    try:
        from plyer import notification
    except ImportError:
        missing_modules.append("plyer")
    
    try:
        import schedule
    except ImportError:
        missing_modules.append("schedule")
    
    # Se houver módulos faltando, mostrar erro
    if missing_modules:
        error_msg = f"""
Módulos necessários não encontrados: {', '.join(missing_modules)}

Para instalar as dependências, execute:
pip install -r requirements.txt

Ou instale manualmente:
pip install {' '.join(missing_modules)}
"""
        print(error_msg)
        
        # Tentar mostrar messagebox se tkinter estiver disponível
        try:
            root = tk.Tk()
            root.withdraw()  # Esconder janela principal
            messagebox.showerror("Dependências Faltando", error_msg)
            root.destroy()
        except:
            pass
        
        sys.exit(1)
    
    # Importar módulos do projeto
    from main_gui import MainApplication
    from config import APP_NAME, VERSION
    
except Exception as e:
    error_msg = f"Erro ao importar módulos:\n{str(e)}\n\nDetalhes:\n{traceback.format_exc()}"
    print(error_msg)
    
    try:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Erro de Importação", error_msg)
        root.destroy()
    except:
        pass
    
    sys.exit(1)

def check_python_version():
    """Verifica se a versão do Python é compatível"""
    if sys.version_info < (3, 7):
        error_msg = f"""
Versão do Python incompatível!

Versão atual: {sys.version}
Versão mínima necessária: Python 3.7

Por favor, atualize o Python para uma versão mais recente.
"""
        print(error_msg)
        
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Versão do Python Incompatível", error_msg)
            root.destroy()
        except:
            pass
        
        return False
    return True

def create_required_directories():
    """Cria diretórios necessários se não existirem"""
    directories = [
        current_dir / "data",
        current_dir / "logs",
        current_dir / "exports"
    ]
    
    for directory in directories:
        try:
            directory.mkdir(exist_ok=True)
        except Exception as e:
            print(f"Aviso: Não foi possível criar diretório {directory}: {e}")

def setup_error_handling():
    """Configura tratamento global de erros"""
    def handle_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        
        error_msg = f"""
Erro inesperado no aplicativo:

{exc_type.__name__}: {exc_value}

Detalhes técnicos:
{traceback.format_exception(exc_type, exc_value, exc_traceback)}

Por favor, reinicie o aplicativo.
"""
        
        print("ERRO CRÍTICO:", error_msg)
        
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Erro Crítico", f"{exc_type.__name__}: {exc_value}")
            root.destroy()
        except:
            pass
    
    sys.excepthook = handle_exception

def main():
    """Função principal do aplicativo"""
    print(f"Iniciando {APP_NAME} v{VERSION}")
    print("="*50)
    
    # Verificações iniciais
    if not check_python_version():
        return 1
    
    # Configurar tratamento de erros
    setup_error_handling()
    
    # Criar diretórios necessários
    create_required_directories()
    
    try:
        # Verificar se o ambiente gráfico está disponível
        test_root = tk.Tk()
        test_root.withdraw()
        test_root.destroy()
        
    except Exception as e:
        error_msg = f"""
Erro ao inicializar interface gráfica:
{str(e)}

Possíveis causas:
- Sistema operacional sem interface gráfica
- Bibliotecas gráficas não instaladas
- Problemas de permissão

Em sistemas Linux, pode ser necessário instalar:
sudo apt-get install python3-tk
"""
        print(error_msg)
        return 1
    
    try:
        print("Inicializando aplicativo...")

        # Criar e executar aplicação principal
        app = MainApplication()
        
        print("Aplicativo finalizado normalmente.")
        return 0
        
    except KeyboardInterrupt:
        print("\nAplicativo interrompido pelo usuário.")
        return 0
        
    except Exception as e:
        error_msg = f"Erro durante execução: {str(e)}"
        print(error_msg)
        traceback.print_exc()
        return 1

def show_help():
    """Mostra informações de ajuda"""
    help_text = f"""
{APP_NAME} v{VERSION}

USO:
    python main.py [opção]

OPÇÕES:
    --help, -h     Mostra esta mensagem de ajuda
    --version, -v  Mostra a versão do aplicativo

DESCRIÇÃO:
    O AutoCuidado é um aplicativo para monitoramento pessoal de saúde que permite:
    
    • Monitoramento de peso com gráficos de progresso
    • Gerenciamento de medicações com alarmes
    • Lembretes automáticos
    • Dicas de saúde
    
REQUISITOS:
    • Python 3.7 ou superior
    • tkinter (interface gráfica)
    • matplotlib (gráficos)
    • plyer (notificações)
    • schedule (agendamentos)

INSTALAÇÃO DE DEPENDÊNCIAS:
    pip install -r requirements.txt

ARQUIVOS DE DADOS:
    Os dados são armazenados em um banco SQLite local (autocuidado.db)

SUPORTE:
    Para mais informações, consulte a documentação do projeto.
"""
    print(help_text)

if __name__ == "__main__":
    # Verificar argumentos da linha de comando
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg in ['--help', '-h']:
            show_help()
            sys.exit(0)
        elif arg in ['--version', '-v']:
            print(f"{APP_NAME} v{VERSION}")
            sys.exit(0)
        else:
            print(f"Argumento desconhecido: {sys.argv[1]}")
            print("Use --help para ver as opções disponíveis.")
            sys.exit(1)
    
    # Executar aplicação
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        print(f"Erro fatal: {e}")
        traceback.print_exc()
        sys.exit(1)
