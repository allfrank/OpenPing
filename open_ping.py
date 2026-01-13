#!/usr/bin/env python3
"""
Open Ping - Monitor de Rede para Linux e macOS
Monitora hosts via ping e mostra notificações de mudança de status
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import threading
import time
from datetime import datetime
import json
import os
import platform
import sys

class PingMonitor:
    def __init__(self, root):
        self.root = root
        self.root.title("Open Ping")
        self.root.geometry("900x600")
        self.root.configure(bg="#2e2e2e")
        
        # Detectar sistema operacional
        self.os_type = platform.system()  # 'Linux', 'Darwin' (macOS), 'Windows'
        
        # Dicionário para armazenar hosts e seus estados
        self.hosts = {}
        self.monitoring = False
        self.config_file = os.path.expanduser("~/.open_ping_config.json")
        
        # Configurar interface
        self.setup_ui()
        
        # Carregar configuração salva
        self.load_config()
        
        # Protocolo de fechamento
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Log do sistema detectado
        self.log(f"Sistema operacional detectado: {self.get_os_name()}")
    
    def setup_ui(self):
        # Frame superior - Controles
        control_frame = tk.Frame(self.root, bg="#2e2e2e")
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Label e Entry para adicionar host
        tk.Label(control_frame, text="Host/IP:", bg="#2e2e2e", fg="white").pack(side=tk.LEFT, padx=5)
        self.host_entry = tk.Entry(control_frame, width=30)
        self.host_entry.pack(side=tk.LEFT, padx=5)
        self.host_entry.bind('<Return>', lambda e: self.add_host())
        
        # Botões
        tk.Button(control_frame, text="Adicionar Host", command=self.add_host, 
                 bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Renomear", command=self.rename_host,
                 bg="#FF9800", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Remover Selecionado", command=self.remove_host,
                 bg="#f44336", fg="white").pack(side=tk.LEFT, padx=5)
        
        self.start_button = tk.Button(control_frame, text="▶ Iniciar Monitoramento", 
                                      command=self.toggle_monitoring, bg="#2196F3", fg="white")
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        # Frame para lista de hosts
        list_frame = tk.Frame(self.root, bg="#2e2e2e")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview para mostrar hosts
        columns = ("Nome", "Host/IP", "Status", "Latência", "Último Check", "Pacotes Perdidos")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="tree headings", height=10)
        
        # Configurar colunas
        self.tree.column("#0", width=0, stretch=tk.NO)
        self.tree.column("Nome", width=180)
        self.tree.column("Host/IP", width=150)
        self.tree.column("Status", width=100)
        self.tree.column("Latência", width=100)
        self.tree.column("Último Check", width=150)
        self.tree.column("Pacotes Perdidos", width=120)
        
        # Cabeçalhos
        self.tree.heading("Nome", text="Nome")
        self.tree.heading("Host/IP", text="Host/IP")
        self.tree.heading("Status", text="Status")
        self.tree.heading("Latência", text="Latência (ms)")
        self.tree.heading("Último Check", text="Último Check")
        self.tree.heading("Pacotes Perdidos", text="Pacotes Perdidos")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configurar tags de cores
        self.tree.tag_configure('online', background='#4CAF50', foreground='white')
        self.tree.tag_configure('offline', background='#f44336', foreground='white')
        self.tree.tag_configure('unknown', background='#757575', foreground='white')
        
        # Frame de log
        log_frame = tk.LabelFrame(self.root, text="Log de Eventos", bg="#2e2e2e", 
                                 fg="white", font=("Arial", 10, "bold"))
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, bg="#1e1e1e", 
                                                 fg="#00ff00", font=("Courier", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def add_host(self):
        host = self.host_entry.get().strip()
        if not host:
            messagebox.showwarning("Aviso", "Digite um host ou IP válido!")
            return
        
        if host in self.hosts:
            messagebox.showinfo("Info", f"Host '{host}' já está na lista!")
            return
        
        # Adicionar host ao dicionário
        self.hosts[host] = {
            'alias': host,  # Nome amigável (inicialmente igual ao host)
            'status': 'unknown',
            'latency': 'N/A',
            'last_check': 'Nunca',
            'lost_packets': 0,
            'total_checks': 0,
            'item_id': None
        }
        
        # Adicionar à treeview com Nome e Host/IP separados
        item_id = self.tree.insert("", tk.END, values=(host, host, "Aguardando...", "N/A", "Nunca", "0/0"))
        self.hosts[host]['item_id'] = item_id
        self.tree.item(item_id, tags=('unknown',))
        
        # Limpar entry
        self.host_entry.delete(0, tk.END)
        
        self.log(f"Host adicionado: {host}")
        self.save_config()
    
    def rename_host(self):
        """Permite renomear um host com um nome amigável"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione um host para renomear!")
            return
        
        if len(selected) > 1:
            messagebox.showwarning("Aviso", "Selecione apenas um host por vez!")
            return
        
        # Obter host selecionado (agora está na segunda coluna)
        item = selected[0]
        values = self.tree.item(item)['values']
        host = values[1]  # Host/IP está na segunda coluna agora
        
        # Verificar se o host existe no dicionário
        if host not in self.hosts:
            messagebox.showerror("Erro", "Host não encontrado!")
            return
        
        # Criar janela de diálogo para renomear
        dialog = tk.Toplevel(self.root)
        dialog.title("Renomear Host")
        dialog.geometry("450x180")
        dialog.configure(bg="#2e2e2e")
        dialog.resizable(False, False)
        
        # Centralizar janela
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Conteúdo do diálogo
        info_frame = tk.Frame(dialog, bg="#2e2e2e")
        info_frame.pack(pady=10)
        
        tk.Label(info_frame, text="Host/IP:", bg="#2e2e2e", fg="#888888", 
                font=("Arial", 9)).grid(row=0, column=0, sticky='e', padx=5)
        tk.Label(info_frame, text=host, bg="#2e2e2e", fg="white", 
                font=("Arial", 10, "bold")).grid(row=0, column=1, sticky='w', padx=5)
        
        tk.Label(dialog, text="Nome amigável:", bg="#2e2e2e", fg="white",
                font=("Arial", 10)).pack(pady=(10, 5))
        
        name_entry = tk.Entry(dialog, width=45, font=("Arial", 10))
        name_entry.pack(pady=5, padx=20)
        name_entry.insert(0, self.hosts[host]['alias'])
        name_entry.select_range(0, tk.END)
        name_entry.focus()
        
        def save_rename():
            new_name = name_entry.get().strip()
            if not new_name:
                messagebox.showwarning("Aviso", "Digite um nome válido!")
                return
            
            # Atualizar alias
            old_name = self.hosts[host]['alias']
            self.hosts[host]['alias'] = new_name
            
            # Atualizar display
            self.update_host_display(host)
            
            self.log(f"Host '{host}' renomeado: '{old_name}' → '{new_name}'")
            self.save_config()
            dialog.destroy()
        
        def cancel_rename():
            dialog.destroy()
        
        # Botões
        button_frame = tk.Frame(dialog, bg="#2e2e2e")
        button_frame.pack(pady=15)
        
        tk.Button(button_frame, text="Salvar", command=save_rename, 
                 bg="#4CAF50", fg="white", width=12, font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancelar", command=cancel_rename, 
                 bg="#757575", fg="white", width=12, font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        
        # Bind Enter para salvar
        name_entry.bind('<Return>', lambda e: save_rename())
        dialog.bind('<Escape>', lambda e: cancel_rename())
    
    def remove_host(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione um host para remover!")
            return
        
        for item in selected:
            values = self.tree.item(item)['values']
            display_name = values[0]  # Nome amigável
            host = values[1]  # Host/IP real
            
            # Remover do dicionário e da treeview
            if host in self.hosts:
                del self.hosts[host]
                self.tree.delete(item)
                self.log(f"Host removido: {display_name} ({host})")
            else:
                self.log(f"Erro ao remover host: {host}", "error")
        
        self.save_config()
    
    def toggle_monitoring(self):
        if not self.monitoring:
            if not self.hosts:
                messagebox.showwarning("Aviso", "Adicione pelo menos um host antes de iniciar!")
                return
            
            self.monitoring = True
            self.start_button.config(text="⏸ Parar Monitoramento", bg="#ff9800")
            self.log("Monitoramento iniciado")
            
            # Iniciar thread de monitoramento para cada host
            for host in self.hosts.keys():
                thread = threading.Thread(target=self.monitor_host, args=(host,), daemon=True)
                thread.start()
        else:
            self.monitoring = False
            self.start_button.config(text="▶ Iniciar Monitoramento", bg="#2196F3")
            self.log("Monitoramento pausado")
    
    def monitor_host(self, host):
        """Monitora um host específico"""
        previous_status = self.hosts[host]['status']
        
        while self.monitoring:
            try:
                # Configurar comando ping de acordo com o sistema operacional
                if self.os_type == 'Darwin':  # macOS
                    ping_cmd = ['ping', '-c', '1', '-W', '2000', host]  # timeout em ms no macOS
                else:  # Linux e outros
                    ping_cmd = ['ping', '-c', '1', '-W', '2', host]
                
                # Executar ping
                result = subprocess.run(
                    ping_cmd,
                    capture_output=True,
                    text=True,
                    timeout=3
                )
                
                current_time = datetime.now().strftime("%H:%M:%S")
                self.hosts[host]['last_check'] = current_time
                self.hosts[host]['total_checks'] += 1
                
                if result.returncode == 0:
                    # Host está online
                    # Extrair latência do output
                    try:
                        output = result.stdout
                        if 'time=' in output:
                            latency = output.split('time=')[1].split()[0]
                            self.hosts[host]['latency'] = latency
                        else:
                            self.hosts[host]['latency'] = '<1'
                    except:
                        self.hosts[host]['latency'] = 'N/A'
                    
                    new_status = 'online'
                else:
                    # Host está offline
                    self.hosts[host]['latency'] = 'N/A'
                    self.hosts[host]['lost_packets'] += 1
                    new_status = 'offline'
                
                # Verificar mudança de status
                if previous_status != new_status and previous_status != 'unknown':
                    if new_status == 'online':
                        self.log(f"✓ {host} voltou ONLINE", "success")
                        self.send_notification(host, "ONLINE", "success")
                    else:
                        self.log(f"✗ {host} ficou OFFLINE", "error")
                        self.send_notification(host, "OFFLINE", "error")
                
                self.hosts[host]['status'] = new_status
                previous_status = new_status
                
                # Atualizar interface
                self.update_host_display(host)
                
            except subprocess.TimeoutExpired:
                self.hosts[host]['status'] = 'offline'
                self.hosts[host]['latency'] = 'Timeout'
                self.hosts[host]['lost_packets'] += 1
                self.update_host_display(host)
            except Exception as e:
                self.log(f"Erro ao pingar {host}: {str(e)}", "error")
            
            # Aguardar antes do próximo ping
            time.sleep(2)
    
    def update_host_display(self, host):
        """Atualiza a exibição de um host na treeview"""
        if host not in self.hosts:
            return
        
        data = self.hosts[host]
        item_id = data['item_id']
        
        # Usar alias se disponível, senão usar o host
        display_name = data.get('alias', host)
        
        status_text = "🟢 Online" if data['status'] == 'online' else "🔴 Offline"
        lost_ratio = f"{data['lost_packets']}/{data['total_checks']}"
        
        # Atualizar valores com Nome e Host/IP separados
        self.tree.item(item_id, values=(
            display_name,  # Coluna 1: Nome amigável
            host,          # Coluna 2: Host/IP real
            status_text,   # Coluna 3: Status
            data['latency'],  # Coluna 4: Latência
            data['last_check'],  # Coluna 5: Último Check
            lost_ratio     # Coluna 6: Pacotes Perdidos
        ))
        
        # Atualizar cor
        tag = data['status']
        self.tree.item(item_id, tags=(tag,))
    
    def send_notification(self, host, status, notification_type):
        """Envia notificação do sistema"""
        try:
            # Usar alias se disponível
            display_name = self.hosts[host].get('alias', host)
            
            # Criar mensagem com formato "Nome - IP"
            if display_name != host:
                notification_label = f"{display_name} - {host}"
            else:
                notification_label = host
            
            if status == "ONLINE":
                title = f"Host ONLINE"
                message = f"{notification_label} voltou a responder!"
            else:
                title = f"Host OFFLINE"
                message = f"{notification_label} não está respondendo!"
            
            if self.os_type == 'Darwin':  # macOS
                # Usar osascript para notificações no macOS
                applescript = f'''
                display notification "{message}" with title "{title}" sound name "default"
                '''
                subprocess.run(['osascript', '-e', applescript], check=False)
                
            else:  # Linux
                # Usar notify-send para notificações no Linux
                if status == "ONLINE":
                    urgency = "normal"
                    icon = "network-transmit-receive"
                else:
                    urgency = "critical"
                    icon = "network-offline"
                
                subprocess.run([
                    'notify-send',
                    '-u', urgency,
                    '-i', icon,
                    '-a', 'Open Ping',
                    title,
                    message
                ], check=False)
        except Exception as e:
            print(f"Erro ao enviar notificação: {e}")
    
    def log(self, message, level="info"):
        """Adiciona mensagem ao log"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if level == "success":
            prefix = "[✓]"
        elif level == "error":
            prefix = "[✗]"
        else:
            prefix = "[ℹ]"
        
        log_message = f"{timestamp} {prefix} {message}\n"
        
        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)
    
    def save_config(self):
        """Salva configuração dos hosts"""
        config = {
            'hosts': []
        }
        
        # Salvar host e alias
        for host, data in self.hosts.items():
            config['hosts'].append({
                'host': host,
                'alias': data.get('alias', host)
            })
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Erro ao salvar configuração: {e}")
    
    def load_config(self):
        """Carrega configuração salva"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    hosts_data = config.get('hosts', [])
                    
                    # Suportar formato antigo (lista de strings) e novo (lista de dicts)
                    for item in hosts_data:
                        if isinstance(item, str):
                            # Formato antigo - apenas host
                            host = item
                            self.host_entry.insert(0, host)
                            self.add_host()
                        elif isinstance(item, dict):
                            # Formato novo - host e alias
                            host = item.get('host')
                            alias = item.get('alias', host)
                            
                            if host:
                                self.host_entry.insert(0, host)
                                self.add_host()
                                # Definir o alias após adicionar
                                if host in self.hosts:
                                    self.hosts[host]['alias'] = alias
                                    self.update_host_display(host)
            except Exception as e:
                print(f"Erro ao carregar configuração: {e}")
    
    def get_os_name(self):
        """Retorna o nome amigável do sistema operacional"""
        if self.os_type == 'Darwin':
            return "macOS"
        elif self.os_type == 'Linux':
            return "Linux"
        elif self.os_type == 'Windows':
            return "Windows"
        else:
            return self.os_type
    
    def on_closing(self):
        """Trata o fechamento da janela"""
        if self.monitoring:
            if messagebox.askokcancel("Sair", "O monitoramento está ativo. Deseja realmente sair?"):
                self.monitoring = False
                self.save_config()
                self.root.destroy()
        else:
            self.save_config()
            self.root.destroy()

def main():
    root = tk.Tk()
    app = PingMonitor(root)
    root.mainloop()

if __name__ == "__main__":
    main()
