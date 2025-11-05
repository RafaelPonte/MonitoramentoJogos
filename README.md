# 🎮 Last Z: Survival Shooter Bot

Bot automatizado para jogar **Last Z: Survival Shooter** no emulador MEmu usando Python.

## 📋 Características

- ✅ Detecção automática de telas usando template matching e OCR
- ✅ Controle automático de movimento e combate
- ✅ Coleta automática de itens
- ✅ Uso automático de habilidades
- ✅ Detecção e mirada em inimigos
- ✅ Sistema de decisões baseado em estados
- ✅ Logging detalhado para debugging
- ✅ Configuração flexível via arquivo .env

## 🛠️ Requisitos

### Software Necessário

1. **Python 3.8+**
2. **MEmu Emulator** (https://www.memuplay.com/)
3. **Tesseract OCR** (para detecção de texto)
   - Windows: https://github.com/UB-Mannheim/tesseract/wiki
   - Adicione o caminho do Tesseract ao PATH

### Dependências Python

Veja `requirements.txt` para lista completa. Principais:
- `pymemuc` - Controle do emulador MEmu
- `opencv-python` - Processamento de imagens
- `pytesseract` - OCR
- `loguru` - Logging

## 📦 Instalação

1. **Clone o repositório:**
```bash
git clone https://github.com/RafaelPonte/MonitoramentoJogos.git
cd MonitoramentoJogos
```

2. **Crie um ambiente virtual (recomendado):**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

4. **Configure o arquivo .env:**
```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite .env com suas configurações
```

5. **Configure o MEmu:**
   - Abra o MEmu
   - Configure resolução para 1080x1920 (ou ajuste no .env)
   - Anote o índice da VM (geralmente 0)
   - Instale Last Z: Survival Shooter no emulador

## ⚙️ Configuração

### Arquivo .env

Edite o arquivo `.env` com suas configurações:

```env
# Caminho para o MEmu (ajuste conforme sua instalação)
MEMUC_PATH=C:/Program Files/Microvirt/MEmu/memuc.exe
VM_INDEX=0

# Resolução (deve corresponder à resolução do emulador)
SCREEN_WIDTH=1080
SCREEN_HEIGHT=1920

# Comportamento do Bot
MOVEMENT_STRATEGY=aggressive  # aggressive, defensive, balanced
AUTO_COLLECT_ITEMS=true
AUTO_USE_SKILLS=true
DODGE_ENABLED=true

# Logging
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
LOG_TO_FILE=true
```

### Ajustando Coordenadas

As coordenadas dos botões podem variar dependendo da resolução. Ajuste em `src/config.py`:

```python
# Controles do jogo
JOYSTICK_CENTER = (200, 1600)
SHOOT_BUTTON = (880, 1600)
SKILL_BUTTONS = [
    (880, 1400),  # Skill 1
    (880, 1250),  # Skill 2
    (880, 1100),  # Skill 3
]
```

**Dica:** Use uma ferramenta de captura de tela com coordenadas para identificar as posições exatas.

## 🚀 Uso

### Modo Básico

```bash
python main.py
```

### Opções Avançadas

```bash
# Especificar VM diferente
python main.py --vm-index 1

# Modo debug (mais logs)
python main.py --debug

# Salvar screenshots para debug
python main.py --save-screenshots

# Especificar caminho do MEmu
python main.py --memuc-path "C:/Custom/Path/memuc.exe"
```

### Durante a Execução

- O bot irá automaticamente:
  - ✅ Detectar a tela atual
  - ✅ Executar ações apropriadas
  - ✅ Jogar o jogo automaticamente
  - ✅ Coletar recompensas
  - ✅ Reiniciar após morte (se configurado)

- Para parar o bot: **Pressione Ctrl+C**

## 🎯 Como Funciona

### Arquitetura

```
┌─────────────────┐
│   LastZBot      │  ← Orquestrador principal
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼────┐ ┌─▼─────────┐
│ Screen │ │  Action   │
│Detector│ │  Handler  │
└────────┘ └───────────┘
```

1. **LastZBot** - Classe principal que coordena tudo
2. **ScreenDetector** - Detecta em qual tela o jogo está
3. **ActionHandler** - Executa ações no emulador

### Fluxo de Execução

```
Captura Screenshot → Detecta Tela → Decide Ação → Executa → Repete
```

### Detecção de Telas

O bot usa múltiplas técnicas para detectar telas:

1. **Template Matching** - Compara com imagens de referência em `templates/`
2. **Análise de Cores** - Detecta padrões de cores específicos
3. **OCR** - Lê texto na tela para identificar estados
4. **Detecção de UI** - Identifica elementos como joysticks e botões

### Estados Suportados

- `main_menu` - Menu principal
- `gameplay` - Durante o jogo
- `loading` - Tela de carregamento
- `reward_screen` - Tela de recompensas
- `level_up` - Seleção de upgrade
- `death_screen` - Tela de morte
- `pause_menu` - Menu de pausa
- `settings` - Configurações
- `unknown` - Estado desconhecido

## 📸 Templates

Para melhorar a detecção, você pode adicionar templates (imagens de referência):

1. Capture screenshots de diferentes telas do jogo
2. Salve em `templates/` com nomes descritivos:
   - `main_menu.png`
   - `gameplay.png`
   - `reward_screen.png`
   - etc.

O bot irá usar essas imagens para identificar telas com maior precisão.

## 🔧 Personalização

### Estratégias de Movimento

Edite em `src/bot/lastz_bot.py`:

```python
def _handle_gameplay(self, screenshot):
    """Sua lógica personalizada aqui"""

    # Exemplo: estratégia agressiva
    if self.action_handler.aim_at_enemy(screenshot):
        self.action_handler.auto_shoot()
        self.action_handler.move_character()  # Move enquanto atira
    else:
        self.action_handler.collect_items(screenshot)
```

### Adicionar Novos Estados

1. Adicione detecção em `src/bot/screen_detector.py`
2. Adicione handler em `src/bot/lastz_bot.py`:

```python
def _handle_new_screen(self, screenshot):
    """Handler para nova tela"""
    logger.info("Na nova tela")
    # Suas ações aqui
```

## 📊 Logs

Logs são salvos em `logs/lastz_bot.log`:

```bash
# Ver logs em tempo real
tail -f logs/lastz_bot.log

# Filtrar por nível
grep ERROR logs/lastz_bot.log
```

## 🐛 Troubleshooting

### Bot não conecta ao MEmu

- ✅ Verifique se o MEmu está instalado corretamente
- ✅ Confirme o caminho em `MEMUC_PATH` no .env
- ✅ Verifique se a VM está rodando: `memuc list`

### Detecção de tela incorreta

- ✅ Adicione templates específicos em `templates/`
- ✅ Ajuste `TEMPLATE_CONFIDENCE` no .env
- ✅ Use `--debug` para ver logs detalhados

### Coordenadas erradas

- ✅ Verifique resolução do emulador
- ✅ Ajuste coordenadas em `src/config.py`
- ✅ Use ferramenta de captura para obter coordenadas exatas

### OCR não funciona

- ✅ Instale Tesseract OCR
- ✅ Adicione ao PATH do sistema
- ✅ Teste: `tesseract --version`

## 📁 Estrutura do Projeto

```
MonitoramentoJogos/
├── src/
│   ├── bot/
│   │   ├── __init__.py
│   │   ├── lastz_bot.py         # Bot principal
│   │   ├── screen_detector.py   # Detecção de telas
│   │   └── action_handler.py    # Ações no emulador
│   ├── utils/
│   │   └── __init__.py
│   ├── __init__.py
│   └── config.py                # Configurações
├── templates/                   # Imagens de referência
├── logs/                        # Arquivos de log
├── config/                      # Configurações extras
├── main.py                      # Script principal
├── requirements.txt             # Dependências
├── .env                         # Configurações locais
└── README.md                    # Este arquivo
```

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## ⚠️ Aviso Legal

Este bot é para fins educacionais e de automação pessoal. Use por sua conta e risco. Certifique-se de que o uso de bots não viola os termos de serviço do jogo.

## 📝 Licença

Este projeto é fornecido "como está", sem garantias.

## 🙏 Agradecimentos

- [pymemuc](https://github.com/pydgets/pymemuc) - Library para controle do MEmu
- [OpenCV](https://opencv.org/) - Processamento de imagens
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) - Reconhecimento de texto

---

Feito com ❤️ para facilitar o gameplay de Last Z: Survival Shooter
