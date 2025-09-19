# AutoCuidado - Monitor de Saúde Pessoal 🏥

Um aplicativo completo para monitoramento pessoal de saúde, desenvolvido em Python com interface gráfica moderna.

## 📋 Funcionalidades

### 🌟 Principais Recursos
- **Monitoramento de Peso**: Registre seu peso regularmente e visualize o progresso em gráficos
- **Gerenciamento de Medicações**: Adicione medicamentos com alarmes e lembretes automáticos
- **Notificações Inteligentes**: Receba lembretes mensais para pesagem e alertas de medicamentos
- **Dicas de Saúde**: Visualize dicas úteis de saúde durante o carregamento do aplicativo
- **Interface Intuitiva**: Design limpo e fácil de usar com sistema de abas

### 📊 Monitoramento de Peso
- Registro de peso com data personalizada
- Gráficos de evolução temporal
- Anotações opcionais para cada medição
- Lembretes automáticos mensais
- Indicadores de tendência (ganho/perda de peso)

### 💊 Controle de Medicações
- Cadastro completo de medicamentos (nome, dosagem, frequência)
- Sistema de alarmes com múltiplos horários
- Registro rápido: "Tomei" ou "Perdi"
- Histórico detalhado dos últimos 30 dias
- Anotações personalizadas para cada medicação

### 🔔 Sistema de Notificações
- Notificações do sistema operacional
- Lembretes configuráveis
- Alertas visuais e sonoros
- Agendamento automático baseado na frequência

## 🛠️ Requisitos do Sistema

### Sistemas Operacionais Suportados
- Windows 10/11
- macOS 10.14+
- Linux (Ubuntu 18.04+, Fedora, etc.)

### Dependências
- **Python**: 3.7 ou superior
- **tkinter**: Interface gráfica (incluído no Python)
- **matplotlib**: Gráficos e visualizações
- **plyer**: Notificações do sistema
- **schedule**: Agendamento de tarefas

## 📥 Instalação

### 1. Clone ou baixe o projeto
```bash
git clone <url-do-repositorio>
cd autocuidado
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

Ou instale manualmente:
```bash
pip install matplotlib plyer schedule
```

### 3. Execute o aplicativo
```bash
python main.py
```

## 🚀 Como Usar

### Primeira Execução
1. Execute `python main.py`
2. Aguarde a splash screen com dicas de saúde
3. O aplicativo abrirá com 4 abas principais

### Monitoramento de Peso
1. Vá para a aba "**⚖️ Monitoramento de Peso**"
2. Digite seu peso atual
3. Adicione anotações se desejar
4. Clique em "**➕ Adicionar**"
5. Visualize seu progresso no gráfico

### Gerenciamento de Medicações
1. Na aba "**💊 Medicações**":
2. Preencha os dados do medicamento:
   - **Nome**: Nome do medicamento
   - **Dosagem**: Ex: "500mg", "1 comprimido"
   - **Frequência**: Escolha na lista (1x, 2x, 3x ao dia, etc.)
   - **Horário**: Primeiro horário (formato HH:MM)
   - **Anotações**: Observações opcionais
3. Clique em "**➕ Adicionar Medicamento**"

### Registro Rápido
1. Use a seção "**⚡ Registro Rápido**"
2. Selecione o medicamento
3. Clique em "**✅ Tomei**" ou "**❌ Perdi**"
4. Adicione anotações se necessário

### Configurações
1. Na aba "**⚙️ Configurações**":
2. Configure notificações
3. Defina o dia do mês para lembrete de peso
4. Salve as alterações

## 📊 Estrutura do Projeto

```
autocuidado/
├── main.py              # Arquivo principal
├── main_gui.py          # Interface principal
├── weight_tab.py        # Aba de monitoramento de peso
├── medication_tab.py    # Aba de medicações
├── splash_screen.py     # Tela de carregamento
├── database.py          # Gerenciamento do banco de dados
├── config.py            # Configurações do aplicativo
├── requirements.txt     # Dependências
├── README.md            # Este arquivo
└── autocuidado.db       # Banco de dados (criado automaticamente)
```

## 💾 Armazenamento de Dados

- **Banco de dados**: SQLite local (`autocuidado.db`)
- **Backup**: Recomenda-se fazer backup regular do arquivo de banco
- **Privacidade**: Todos os dados ficam armazenados localmente no seu computador

## 🎨 Personalização

### Cores e Temas
Edite o arquivo `config.py` para alterar:
- Cores principais (`MAIN_COLOR`, `SECONDARY_COLOR`)
- Dicas de saúde (`HEALTH_TIPS`)
- Configurações padrão

### Dicas de Saúde
Adicione suas próprias dicas editando a lista `HEALTH_TIPS` em `config.py`:

```python
HEALTH_TIPS = [
    "🍎 Sua dica personalizada aqui",
    "💧 Outra dica interessante",
    # ... mais dicas
]
```

## 🔧 Solução de Problemas

### Erro: "Módulos necessários não encontrados"
```bash
pip install matplotlib plyer schedule
```

### Erro: "Erro ao inicializar interface gráfica"
**Linux:**
```bash
sudo apt-get install python3-tk
```

**macOS:**
```bash
brew install python-tk
```

### Notificações não funcionam
- **Windows**: Verifique se as notificações estão habilitadas
- **Linux**: Instale `libnotify-bin`
- **macOS**: Permita notificações nas configurações do sistema

### Gráficos não aparecem
- Verifique se matplotlib está instalado corretamente
- Pode ser necessário instalar: `pip install matplotlib --upgrade`

## 🏃‍♂️ Executando via Linha de Comando

```bash
# Executar normalmente
python main.py

# Ver ajuda
python main.py --help

# Ver versão
python main.py --version
```

## 🤝 Contribuições

Este projeto foi desenvolvido como sistema de autocuidado. Sugestões e melhorias são bem-vindas!

### Como contribuir:
1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📝 Licença

Este projeto é de uso pessoal e educacional.

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique a seção de **Solução de Problemas**
2. Execute com `python main.py --help` para ver opções
3. Verifique se todas as dependências estão instaladas

## 🆕 Próximas Versões

### Recursos Planejados:
- [ ] Exportação de dados para Excel/CSV
- [ ] Importação de dados
- [ ] Relatórios detalhados
- [ ] Múltiplos perfis de usuário
- [ ] Sincronização em nuvem
- [ ] Gráficos mais avançados
- [ ] Integração com dispositivos de saúde

---

**AutoCuidado v1.0.0** - Desenvolvido com ❤️ para cuidar da sua saúde!
