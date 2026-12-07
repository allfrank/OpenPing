# Open Ping - Monitor de Rede para Linux, macOS e Windows

Um programa de monitoramento de rede similar ao VMPing, desenvolvido para monitorar vários hosts ao mesmo tempo, com um card para cada host. Funciona em Linux, macOS e Windows.

## 🚀 Características

- ✅ **Interface Gráfica Intuitiva** - Interface moderna com tema escuro
- 🗂️ **Cards por Host** - Cada host tem seu próprio card, em uma grade de 3 colunas com rolagem
- 🎨 **Indicadores Visuais** - Verde para online, laranja para latência alta, vermelho para offline
- 🔔 **Notificações do Sistema** - Alertas quando um host fica offline ou volta a responder (Linux e macOS)
- 🏷️ **Nomes Personalizados** - Renomeie hosts com nomes amigáveis, mantendo o IP visível no título do card
- 📊 **Estatísticas por Host** - Pacotes enviados, falhas, % de perda e última latência
- ⏸️ **Pausar por Host** - Pause o monitoramento de um host sem remover o card
- 🧹 **Limpar Log** - Limpe o log e zere as estatísticas de um card
- ➕ **Vários Hosts de Uma Vez** - Adicione vários hosts separados por vírgula ou espaço
- 🖥️ **Multiplataforma** - Funciona em Linux, macOS e Windows

## 📋 Requisitos

- Python 3.6 ou superior
- Tkinter (geralmente já vem com o Python; no Linux, instale o pacote `python3-tk`)
- Para notificações no Linux: `libnotify-bin` (comando `notify-send`)

> ⚠️ **Limitação atual:** os hosts adicionados **não são salvos** ao fechar o programa. Ao abrir novamente, é preciso adicionar os hosts outra vez.

## 🔧 Instalação

### Método 1: Instalação Automática (Linux e macOS)

```bash
# Torne o script de instalação executável
chmod +x install.sh

# Execute o instalador universal
./install.sh
```

O instalador detecta o sistema operacional e executa o instalador apropriado (`install_linux.sh` ou `install_macos.sh`).

### Método 2: Instalação Manual

#### Linux (Zorin OS, Ubuntu, Debian, Fedora, etc.)

```bash
# Debian/Ubuntu/Zorin OS
sudo apt update
sudo apt install -y python3 python3-tk libnotify-bin

# Fedora
sudo dnf install -y python3 python3-tkinter libnotify

# Tornar o programa executável
chmod +x open_ping.py
```

#### macOS

```bash
# Verificar se o Python está instalado
python3 --version

# Se não estiver instalado, instale via Homebrew:
brew install python3

# Se o Tkinter não estiver disponível (raro):
brew install python-tk@3.11

# Tornar o programa executável
chmod +x open_ping.py
```

#### Windows

O instalador automático ainda não cobre o Windows. Instale manualmente:

1. Baixe o Python em https://www.python.org/downloads/ e, na instalação, marque **"Add Python to PATH"**
2. O Tkinter já vem incluído com o Python no Windows
3. Execute o programa com:

```powershell
python open_ping.py
```

> No Windows, as notificações do sistema ainda não são suportadas — o monitoramento e os cards funcionam normalmente.

## 🎯 Como Usar

### Iniciando o Programa

```bash
# Opção 1
./open_ping.py

# Opção 2
python3 open_ping.py
```

### Uso Básico

1. **Adicionar Hosts**
   - Digite o hostname ou endereço IP no campo "IP(s) ou Host(s):"
   - Clique em **"Adicionar"** ou pressione Enter
   - Exemplos: `google.com`, `8.8.8.8`, `192.168.1.1`
   - O monitoramento de cada host começa automaticamente, sem precisar clicar em "Iniciar"

2. **Adicionar Vários Hosts de Uma Vez**
   - Separe por vírgula ou espaço: `8.8.8.8, 1.1.1.1, google.com`
   - Use o formato `IP=Nome` para já adicionar com nome personalizado: `192.168.1.1=Roteador, 8.8.8.8=Google DNS`

3. **Renomear um Host**
   - Clique no botão **"✎ Nome"** do card, ou dê um duplo clique no título do card
   - Digite um nome amigável (ex: "Servidor Principal", "Roteador Casa")
   - O título passa a mostrar `Nome (IP)` — deixe em branco para exibir só o IP

4. **Pausar um Host**
   - Clique em **"Pausar"** no card para interromper o ping daquele host
   - Clique em **"Retomar"** para voltar a monitorar

5. **Limpar um Card**
   - Clique em **"Limpar"** para apagar o log do card e zerar as estatísticas (enviados, falhas e % de perda)

6. **Remover um Host**
   - Clique no **"✕"** no canto do card

### Cores dos Cards

| Cor | Significado |
|-----|-------------|
| 🟢 Verde | Host online, latência até 150 ms |
| 🟠 Laranja | Host online, latência acima de 150 ms |
| 🔴 Vermelho | Host offline (timeout) |
| ⚫ Cinza | Card pausado |

### Informações de Cada Card

- **Estatísticas:** `Env: X | Falhas: Y (Z%) | última latência em ms`
- **Log:** últimas respostas com horário (`[HH:MM:SS] Resposta: 12.3 ms TTL=...`), limitado às 100 linhas mais recentes

### Notificações

Você receberá uma notificação do sistema sempre que um host mudar de estado:

- Um host ficar offline
- Um host voltar a responder

As notificações mostram o nome personalizado, quando houver, e o IP. Exemplo: `DOWN: Servidor Principal — Servidor Principal (192.168.1.100) parou de responder.`

No macOS, é preciso permitir notificações para o Terminal ou aplicativo que está executando o programa: **Preferências do Sistema → Notificações**, ative **Permitir notificações** para o Terminal.

## 📝 Exemplos de Uso

### Monitorar Servidores

```
Adicione:
192.168.1.100=Servidor Web, 192.168.1.101=Servidor Database, 192.168.1.102=Servidor de Arquivos
```

### Monitorar Conectividade de Internet

```
Adicione:
8.8.8.8=Google DNS, 1.1.1.1=Cloudflare DNS, google.com=Google
```

### Monitorar Rede Local

```
Adicione:
192.168.1.1=Roteador Principal, 192.168.1.10=NAS Casa, 192.168.1.50=Impressora Escritório
```

## ⚙️ Configurações

- **Intervalo de Ping**: 1 segundo entre cada verificação por host
- **Timeout**: 1 segundo por tentativa (Linux, macOS e Windows)
- **Latência alta**: acima de 150 ms, o card fica laranja
- **Threads**: uma thread independente por host
- **Notificações**: sistema nativo (`notify-send` no Linux, `osascript` no macOS; sem suporte no Windows)

## 🛠️ Solução de Problemas

### O programa não inicia

```bash
# Verificar se o Python está instalado
python3 --version

# Verificar se o Tkinter está instalado
python3 -c "import tkinter"

# Se der erro, instale:
# Debian/Ubuntu: sudo apt install python3-tk
# Fedora: sudo dnf install python3-tkinter
# macOS: brew reinstall python-tk@3.11
```

### Notificações não aparecem (Linux)

```bash
# Instalar libnotify-bin
sudo apt install libnotify-bin   # Debian/Ubuntu
sudo dnf install libnotify       # Fedora

# Testar notificações
notify-send "Teste" "Testando notificação"
```

### Notificações não aparecem (macOS)

1. Abra **Preferências do Sistema → Notificações**
2. Encontre **Terminal** na lista
3. Ative **Permitir notificações**
4. Teste executando:

```bash
osascript -e 'display notification "Teste" with title "Testando"'
```

### Permissão negada

```bash
# Tornar o arquivo executável
chmod +x open_ping.py
```

### "Command not found: ping"

**Linux:**

```bash
# Instalar iputils-ping (geralmente já vem instalado)
sudo apt install iputils-ping    # Debian/Ubuntu
sudo dnf install iputils         # Fedora
```

**macOS:**

```bash
# O comando ping já vem instalado no macOS
# Se não estiver funcionando, pode ser um problema de PATH
# Tente usar o caminho completo:
/sbin/ping -c 1 google.com
```

## 🔐 Requisitos de Permissão

O programa não requer permissões de root/sudo para funcionar. Ele usa o comando `ping` padrão do sistema, que já possui as permissões necessárias.

## 📄 Licença

Este programa é fornecido como está, sem garantias.
Livre para uso pessoal e comercial.

## 🤝 Contribuindo

Sugestões e melhorias são bem-vindas!

## 📞 Suporte

Se encontrar problemas:
1. Verifique se todas as dependências estão instaladas
2. Consulte a seção "Solução de Problemas"
3. Verifique o log de eventos no card do host

## 🎉 Aproveite!

Agora você tem um monitor de rede poderoso e visual para seu Linux, macOS ou Windows!
