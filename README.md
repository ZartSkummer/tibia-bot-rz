# Tibia Bot RZ

Author: Desenvolvedor Fullstack Sênior
Status: MVP (Versão 1.0)
License: MIT (implícito)

## 📋 Descrição do Projeto

O **Bot RZ** é uma ferramenta de automação para Windows desenvolvida em Python 3.14. O projeto utiliza a biblioteca nativa `ctypes` para envio de comandos de baixo nível ao sistema operacional (`SendInput`), garantindo compatibilidade e funcionamento robusto em jogos e aplicações que bloqueiam automações simples (como `pyautogui`).

A aplicação possui uma interface gráfica moderna (baseada em `tkinter` e estilizada com o tema Catppuccin Mocha) e opera de forma *thread-safe*, garantindo que múltiplas tarefas de automação não entrem em conflito.

## ✨ Funcionalidades

1.  **⌨ Hotkeys (Teclado)**
    - 5 slots independentes configuráveis.
    - Suporte a teclas de função (F1-F12), letras e números.
    - Intervalo configurável com **variação aleatória de +20%** para humanização.

2.  **🖱 Auto Clique Direito**
    - Clica com o botão direito na posição atual do mouse.
    - Intervalo configurável com +20% de randomização.

3.  **🛡 Anti-Idle Inteligente**
    - Executa uma rotina a cada 10 a 13 minutos (aleatório).
    - Segura `Ctrl` e pressiona setas (`↑`, `→`, `↓`, `←`) para evitar desconexão por inatividade.

4.  **🎣 Pesca Automática**
    - Detecção visual de imagem (Vara + Água).
    - Utiliza `OpenCV` com template matching em escala de cinza (ignora variações de cor/brilho).
    - Fluxo: Clica na vara (botão direito) -> Clica na água (botão esquerdo).

5.  **⚔ Target de Monstros**
    - Detecção visual do nome do monstro na tela.
    - Clica automaticamente no centro do alvo detectado.

6.  **🔒 Sistema de Segurança (Mutex)**
    - Ações são mutuamente exclusivas. Se o Anti-Idle ativar, o Hotkey espera.
    - Intervalo de segurança de 1 segundo entre ações distintas.

## 🛠 Pré-requisitos

- **Windows 10/11**
- **Python 3.10+** (Recomendado 3.14)
- Bibliotecas Python (instaláveis via `pip`):
  - `numpy`
  - `opencv-python-headless`
  - `Pillow`
  - `mss`

## 🚀 Como Executar (Código Fonte)

1.  Clone o repositório ou baixe os arquivos.
2.  Instale as dependências:
    ```bash
    pip install numpy opencv-python-headless Pillow mss
    ```
    *Nota: `tkinter` e `ctypes` já vêm instalados no Python padrão.*
3.  Execute o script principal:
    ```bash
    python bot_rz.py
    ```

## 📦 Como Compilar (.exe)

Para criar um executável standalone (sem necessidade de Python instalado):

1.  Instale o PyInstaller:
    ```bash
    pip install pyinstaller
    ```
2.  Execute o comando de build:
    ```bash
    python -m PyInstaller --onefile --windowed --name BotRZ --clean bot_rz.py
    ```
3.  O executável será gerado na pasta `dist/BotRZ.exe`.

## 📂 Estrutura de Arquivos

```
/tibia-bot-rz
├── bot_rz.py            # Código fonte principal da aplicação
├── bot_rz.spec          # Arquivo de especificação do PyInstaller
├── diagnostico.log      # Log de diagnóstico (gerado em caso de erro)
├── bot_rz.log           # Log de execução do bot
├── README.md            # Documentação do projeto
├── .gitignore           # Arquivos ignorados pelo Git
└── dist/
    └── BotRZ.exe        # Executável compilado
```

## 🐛 Troubleshooting

- **Simulação de Teclas não funciona:**
  - O bot usa `SendInput` (nível de hardware). Certifique-se de que nenhum software de segurança (antivírus/anti-cheat de kernel) esteja bloqueando inputs sintéticos.
  - Tente executar o `BotRZ.exe` ou o terminal como **Administrador**.

- **Imagens não detectadas:**
  - Certifique-se de que as imagens de referência (`.png` recomendados) sejam:
    - Pequenas (apenas o detalhe único do objeto/nome).
    - Recortadas da própria tela do jogo (screenshot).
  - O bot usa escala de cinza, então cor não importa, mas a forma sim.

## 📜 Licença

Desenvolvido sob demanda. Uso livre para fins educacionais e pessoais.
