import threading
from socket import AF_INET, SOCK_STREAM, socket
from customtkinter import CTk, CTkButton, CTkEntry, CTkFrame, CTkLabel, CTkTextbox, END, set_appearance_mode


HOST, PORT = "4.tcp.eu.ngrok.io", 11525
set_appearance_mode("black")




class MainWindow(CTk):
   def __init__(self):
       super().__init__()
       self.geometry("620x440")
       self.minsize(430, 300)
       self.title("LogiTalk")
       self.configure(fg_color="#302f2d")


       self.username = "Гість"
       self.sock = None
       self.is_show_menu = False
       self.menu_widgets = []


       self.grid_columnconfigure(0, minsize=38, weight=0)
       self.grid_columnconfigure(1, weight=1)
       self.grid_rowconfigure(0, weight=1)


       # бокове меню зліва
       self.menu_frame = CTkFrame(
           self, width=38, corner_radius=2, fg_color="#252625", border_width=3,
           border_color="#080807"
       )
       self.menu_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")
       self.menu_frame.grid_propagate(False)


       self.btn = CTkButton(
           self.menu_frame,
           text="▶️",
           width=30,
           height=30,
           corner_radius=8,
           fg_color="white",
           text_color="black",
           command=self.toggle_menu,
           hover_color="white",
           border_color="#080807",
           border_width=3
       )
       self.btn.place(x=4, y=4)


       # основне поле вікна
       self.chat_field = CTkTextbox(
           self,
           font=("chicken script", 14),
           state="disabled",
           fg_color="#252625",
           text_color="white",
           border_width=2,
           border_color="#141413",
           corner_radius=12,
       )
       self.chat_field.grid(row=0, column=1, columnspan=2, padx=8, pady=(8, 6), sticky="nsew")


       # нижня панель
       self.message_entry = CTkEntry(
           self,
           placeholder_text="Напишіть повідомлення...",
           height=38,
           font=("Arial", 13),
           fg_color="#ffffff",
           text_color="#0f172a",
           border_color="#0c010d",
           corner_radius=10,
           border_width=3
       )
       self.message_entry.grid(row=1, column=1, padx=(8, 6), pady=(0, 8), sticky="ew")
       self.message_entry.bind("<Return>", lambda _: self.send_message())


       self.send_button = CTkButton(
           self,
           text="↩",
           font=("Arial",32),
           width=92,
           height=38,
           corner_radius=10,
           fg_color="white",
           hover_color="#1d4ed8",
           command=self.send_message,
           text_color="black",
           border_color="#0c010d",
           border_width=3
       )
       self.send_button.grid(row=1, column=2, padx=(0, 8), pady=(0, 8))


       self.connect_server()


   def connect_server(self):
       try:
           self.sock = socket(AF_INET, SOCK_STREAM)
           self.sock.connect((HOST, PORT))
           self.send_raw(f"SYS@{self.username}@{self.username} приєднався(лась) до чату!\n")
           threading.Thread(target=self.recv_message, daemon=True).start()
       except Exception as e:
           self.add_message(f"Не вдалося підключитися до сервера: {e}")


   def send_raw(self, payload):
       if self.sock:
           self.sock.sendall(payload.encode("utf-8"))


   def toggle_menu(self):
       self.is_show_menu = not self.is_show_menu
       self.btn.configure(text="◀️" if self.is_show_menu else "▶️")


       if self.is_show_menu and not self.menu_widgets:
           lbl = CTkLabel(self.menu_frame, text="Ім'я", font=("chicken script", 13, "bold"),
                          text_color="white")
           lbl.pack(pady=(46, 4))
           self.entry = CTkEntry(
               self.menu_frame,
               placeholder_text="Введіть ім'я...",
               fg_color="#f8fafc",
               text_color="#0f172a",
               border_color="#080807",
               corner_radius=2,
           )
           self.entry.insert(0, self.username)
           self.entry.pack(pady=4, padx=10, fill="x")
           save_btn = CTkButton(
               self.menu_frame,
               text="Зберегти",
               corner_radius=8,
               fg_color="#1a1918",
               hover_color="#141413",
               command=self.save_name,
               border_color="#080807",
               border_width=2
           )
           save_btn.pack(pady=8, padx=10, fill="x")
           self.menu_widgets = [lbl, self.entry, save_btn]


       w = 200 if self.is_show_menu else 38
       self.menu_frame.configure(width=w)
       self.grid_columnconfigure(0, minsize=w)
       if not self.is_show_menu:
           for widget in self.menu_widgets:
               widget.destroy()
           self.menu_widgets.clear()


   def save_name(self):
       new_name = self.entry.get().strip()
       if new_name and new_name != self.username:
           old_name, self.username = self.username, new_name
           self.add_message(f"[SYSTEM] Ім'я змінено: {old_name} -> {self.username}")
           try:
               self.send_raw(f"SYS@{self.username}@{old_name} змінив(ла) ім'я на {self.username}\n")
           except Exception:
               pass


   def add_message(self, text):
       self.chat_field.configure(state="normal")
       self.chat_field.insert(END, text + "\n")
       self.chat_field.see(END)
       self.chat_field.configure(state="disabled")


   def send_message(self):
       msg = self.message_entry.get().strip()
       if msg:
           self.add_message(f"{self.username}: {msg}")
           try:
               self.send_raw(f"TEXT@{self.username}@{msg}\n")
           except Exception as e:
               self.add_message(f"[SYSTEM] Помилка відправки: {e}")
       self.message_entry.delete(0, END)


   def recv_message(self):
       buffer = ""
       while True:
           try:
               chunk = self.sock.recv(4096)
               if not chunk:
                   break
               buffer += chunk.decode("utf-8", errors="replace")
               while "\n" in buffer:
                   line, buffer = buffer.split("\n", 1)
                   if line.strip():
                       self.after(0, self.handle_line, line.strip())
           except Exception:
               break
       if self.sock:
           try:
               self.sock.close()
           except Exception:
               pass


   def handle_line(self, line):
       parts = line.split("@", 3)
       if parts[0] == "TEXT" and len(parts) >= 3:
           self.add_message(f"{parts[1]}: {parts[2]}")
       elif parts[0] == "SYS" and len(parts) >= 3:
           self.add_message(f"[SYSTEM] {parts[2]}")
       else:
           self.add_message(line)




if __name__ == "__main__":
   MainWindow().mainloop()
