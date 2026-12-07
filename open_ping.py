import tkinter as tk
from tkinter import ttk, simpledialog
import subprocess
import threading
import time
import queue
import platform
import re
from datetime import datetime

class PingBox(tk.Frame):
    def __init__(self, parent, host, on_remove, custom_name=""):
        super().__init__(parent, bd=2, relief="ridge", bg="#1e1e1e")
        self.host = host
        self.custom_name = custom_name.strip()
        self.running = True
        self.paused = False
        self.on_remove = on_remove
        self.last_status = "unknown"
        self.os_name = platform.system()
        
        # Estatísticas
        self.sent = 0
        self.lost = 0
        
        # Cabeçalho Principal
        self.header_frame = tk.Frame(self, bg="#1e1e1e")
        self.header_frame.pack(fill="x", padx=5, pady=(5, 2))
        
        self.lbl_host = tk.Label(
            self.header_frame, text=self.get_header_text(), font=("Consolas", 12, "bold"),
            fg="white", bg="#1e1e1e", cursor="hand2"
        )
        self.lbl_host.pack(side="left")
        # Permite renomear dando duplo clique no título do card
        self.lbl_host.bind("<Double-Button-1>", lambda e: self.rename_host())
        
        self.btn_remove = tk.Button(
            self.header_frame, text="✕", bg="#c0392b", fg="white",
            font=("Arial", 8, "bold"), relief="flat", width=3, command=self.remove
        )
        self.btn_remove.pack(side="right", padx=(2, 0))

        self.btn_clear = tk.Button(
            self.header_frame, text="Limpar", bg="#636e72", fg="white",
            font=("Arial", 8), relief="flat", command=self.clear_log
        )
        self.btn_clear.pack(side="right", padx=2)

        self.btn_pause = tk.Button(
            self.header_frame, text="Pausar", bg="#636e72", fg="white",
            font=("Arial", 8), relief="flat", command=self.toggle_pause
        )
        self.btn_pause.pack(side="right", padx=2)

        self.btn_rename = tk.Button(
            self.header_frame, text="✎ Nome", bg="#0984e3", fg="white",
            font=("Arial", 8), relief="flat", command=self.rename_host
        )
        self.btn_rename.pack(side="right", padx=2)

        # Barra de Estatísticas (Env / Perd / Loss % / Último ms)
        self.lbl_stats = tk.Label(
            self, text="Env: 0 | Falhas: 0 (0%) | -- ms",
            font=("Consolas", 9), fg="#dfe6e9", bg="#1e1e1e", anchor="w"
        )
        self.lbl_stats.pack(fill="x", padx=8, pady=(0, 4))
        
        # Área de Log
        self.text_log = tk.Text(
            self, height=6, width=38, bg="#0d0d0d", fg="#2ecc71",
            font=("Consolas", 9), bd=0, highlightthickness=0
        )
        self.text_log.pack(padx=8, pady=(0, 8), fill="both", expand=True)
        
        self.queue = queue.Queue()
        self.thread = threading.Thread(target=self.ping_worker, daemon=True)
        self.thread.start()
        
        self.update_gui()

    def get_header_text(self):
        if self.custom_name:
            return f"{self.custom_name} ({self.host})"
        return self.host

    def rename_host(self):
        novo_nome = simpledialog.askstring(
            "Renomear Host",
            f"Digite um nome para identificar o IP {self.host}:\n(Deixe em branco para exibir apenas o IP)",
            initialvalue=self.custom_name,
            parent=self
        )
        if novo_nome is not None:
            self.custom_name = novo_nome.strip()
            self.lbl_host.config(text=self.get_header_text())

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.btn_pause.config(text="Retomar", bg="#e67e22")
            self.set_card_color("#636e72")
        else:
            self.btn_pause.config(text="Pausar", bg="#636e72")

    def clear_log(self):
        self.text_log.delete("1.0", "end")
        self.sent = 0
        self.lost = 0
        self.lbl_stats.config(text="Env: 0 | Falhas: 0 (0%) | -- ms")

    def set_card_color(self, color):
        self.config(bg=color)
        self.header_frame.config(bg=color)
        self.lbl_host.config(bg=color)
        self.lbl_stats.config(bg=color)

    def ping_worker(self):
        while self.running:
            if self.paused:
                time.sleep(0.5)
                continue

            if self.os_name == "Darwin":  # macOS
                cmd = ['ping', '-c', '1', '-t', '1', self.host]
            elif self.os_name == "Windows":
                cmd = ['ping', '-n', '1', '-w', '1000', self.host]
            else:  # Linux (Fedora, Zorin OS, etc.)
                cmd = ['ping', '-c', '1', '-W', '1', self.host]
                
            try:
                result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                if result.returncode == 0:
                    output = result.stdout
                    time_match = re.search(r'(?:time|tempo)[=<]\s*([\d\.]+)\s*ms', output, re.IGNORECASE)
                    ttl_match = re.search(r'ttl=(\d+)', output, re.IGNORECASE)
                    
                    latency = float(time_match.group(1)) if time_match else 0.0
                    ttl_str = f"TTL={ttl_match.group(1)}" if ttl_match else ""
                    
                    msg = f"Resposta: {latency:.1f} ms {ttl_str}".strip()
                    self.queue.put(("up", msg, latency))
                else:
                    self.queue.put(("down", "Esgotado o tempo limite do pedido.", None))
            except Exception:
                self.queue.put(("down", "Erro de rede / Host não encontrado", None))
            
            time.sleep(1)

    def send_notification(self, titulo, corpo):
        try:
            if self.os_name == "Linux":
                subprocess.Popen(['notify-send', '-a', 'vmPing', titulo, corpo])
            elif self.os_name == "Darwin":
                apple_script = f'display notification "{corpo}" with title "{titulo}"'
                subprocess.Popen(['osascript', '-e', apple_script])
        except Exception:
            pass

    def update_gui(self):
        if not self.running:
            return
        
        try:
            while True:
                status, msg, latency = self.queue.get_nowait()
                now_str = datetime.now().strftime("%H:%M:%S")
                
                self.sent += 1
                if status == "down":
                    self.lost += 1
                
                loss_pct = (self.lost / self.sent) * 100 if self.sent > 0 else 0.0
                lat_str = f"{latency:.1f} ms" if latency is not None else "TIMEOUT"
                self.lbl_stats.config(
                    text=f"Env: {self.sent} | Falhas: {self.lost} ({loss_pct:.0f}%) | {lat_str}"
                )

                # Notificação exibindo o nome personalizado (se existir)
                if self.last_status != "unknown" and self.last_status != status:
                    nome_alerta = self.custom_name if self.custom_name else self.host
                    detalhe_host = f"{self.custom_name} ({self.host})" if self.custom_name else self.host

                    if status == "up":
                        self.send_notification(
                            f"UP: {nome_alerta}",
                            f"{detalhe_host} voltou a responder!"
                        )
                    else:
                        self.send_notification(
                            f"DOWN: {nome_alerta}",
                            f"{detalhe_host} parou de responder."
                        )
                        
                self.last_status = status
                
                if status == "up":
                    bg_color = "#d35400" if (latency and latency > 150) else "#27ae60"
                    fg_log = "#2ecc71"
                else:
                    bg_color = "#c0392b"
                    fg_log = "#ff7675"

                if not self.paused:
                    self.set_card_color(bg_color)
                
                self.text_log.config(fg=fg_log)
                self.text_log.insert("end", f"[{now_str}] {msg}\n")
                self.text_log.see("end")
                
                if int(self.text_log.index('end-1c').split('.')[0]) > 100:
                    self.text_log.delete('1.0', '2.0')
                    
        except queue.Empty:
            pass
        
        self.after(200, self.update_gui)

    def remove(self):
        self.running = False
        self.destroy()
        self.on_remove()


class VMPingClone(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Monitor de Hosts Simultâneos")
        self.geometry("1080x650")
        self.configure(bg="#2d3436")
        
        top_frame = tk.Frame(self, bg="#2d3436", pady=10)
        top_frame.pack(fill="x", side="top")
        
        lbl = tk.Label(
            top_frame, text="IP(s) ou Host(s):", bg="#2d3436",
            fg="white", font=("Arial", 11, "bold")
        )
        lbl.pack(side="left", padx=(15, 5))
        
        self.entry_host = tk.Entry(top_frame, font=("Consolas", 11), width=35)
        self.entry_host.pack(side="left", padx=5)
        self.entry_host.bind("<Return>", lambda event: self.add_host())
        
        btn_add = tk.Button(
            top_frame, text="Adicionar", font=("Arial", 10, "bold"),
            bg="#0984e3", fg="white", relief="flat", padx=12, command=self.add_host
        )
        btn_add.pack(side="left", padx=5)

        lbl_hint = tk.Label(
            top_frame, text="(Dica: use 'IP=Nome' ou clique em '✎ Nome' no card para renomear)",
            bg="#2d3436", fg="#b2bec3", font=("Arial", 9)
        )
        lbl_hint.pack(side="left", padx=10)
        
        # Container com Scrollbar
        container = tk.Frame(self, bg="#2d3436")
        container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.canvas = tk.Canvas(container, bg="#2d3436", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.grid_frame = tk.Frame(self.canvas, bg="#2d3436")

        self.grid_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))
        self.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        self.boxes = []
        self.columns = 3
        self.entry_host.focus_set()

    def on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def add_host(self):
        raw_input = self.entry_host.get().strip()
        if not raw_input:
            return
            
        # Separa múltiplos itens por vírgula
        items = [item.strip() for item in raw_input.split(',') if item.strip()]
        
        # Caso não tenha vírgula e nem '=', permite separar por espaço
        if len(items) == 1 and '=' not in items[0]:
            items = [item.strip() for item in items[0].split() if item.strip()]

        for item in items:
            if '=' in item:
                host_part, name_part = item.split('=', 1)
                host, custom_name = host_part.strip(), name_part.strip()
            else:
                host, custom_name = item.strip(), ""
                
            if host:
                box = PingBox(self.grid_frame, host, self.rearrange_grid, custom_name=custom_name)
                self.boxes.append(box)
            
        self.rearrange_grid()
        self.entry_host.delete(0, "end")

    def rearrange_grid(self):
        self.boxes = [b for b in self.boxes if b.winfo_exists()]
        for i, box in enumerate(self.boxes):
            row = i // self.columns
            col = i % self.columns
            box.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            
        for col in range(self.columns):
            self.grid_frame.grid_columnconfigure(col, weight=1, uniform="col")


if __name__ == "__main__":
    app = VMPingClone()
    app.mainloop()