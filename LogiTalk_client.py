import threading
from socket import *
from customtkinter import *

set_appearance_mode("dark")
set_default_color_theme("blue")


class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('500x400')
        self.title('Потужний чат')
        self.label = None
        self.entry_username = None
        self.save_button = None
        self.theme_button = None
        self.tck_button = None

        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        self.menu_frame = CTkFrame(self, width=30)
        self.menu_frame.grid(row=0, column=0, rowspan=2, sticky='nsw')
        self.menu_frame.pack_propagate(False)

        self.is_show_menu = False
        self.speed_animate_menu = -5

        self.btn = CTkButton(self, text='▶️', command=self.toggle_show_menu, width=30)
        self.btn.place(x=0, y=0)

        self.chat_field = CTkTextbox(self, font=('Arial', 14), state='disable')
        self.chat_field.grid(row=0, column=1, sticky='nsew', padx=5, pady=5)

        self.entry_frame = CTkFrame(self, fg_color="transparent")
        self.entry_frame.grid(row=1, column=1, sticky='sew', padx=5, pady=(0, 5))

        self.entry_frame.grid_columnconfigure(0, weight=1)
        self.entry_frame.grid_columnconfigure(1, weight=0)

        self.send_button = CTkButton(self.entry_frame, text='Надіслати', width=80, height=40, command=self.send_message)
        self.send_button.grid(row=0, column=1, sticky='e')

        self.message_entry = CTkEntry(self.entry_frame, placeholder_text='Введіть повідомлення:', height=40)
        self.message_entry.grid(row=0, column=0, sticky='ew', padx=(0, 5))

        self.message_entry.bind("<Return>", self.send_message_event)

        self.username = 'НЕ ТЦК'
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('localhost', 8080))

            hello = f"SYSTEM@{self.username}@приєднався(лась) до чату!\n"
            self.sock.send(hello.encode('utf-8'))
            threading.Thread(target=self.recv_message, daemon=True).start()
        except Exception as e:
            print(f"Не вдалося підключитися до сервера: {e}")
            self.after(200, lambda: self.add_message(f"[SYSTEM] Не вдалося підключитися: {e}"))

    def send_message_event(self, event):
        self.send_message()

    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu = False
            self.speed_animate_menu *= -1
            self.btn.configure(text='▶️')
            self.show_menu()
        else:
            self.is_show_menu = True
            self.speed_animate_menu *= -1
            self.btn.configure(text='◀️')
            self.show_menu()

            self.label = CTkLabel(self.menu_frame, text="Ваше ім'я:")
            self.label.pack(pady=(40, 5))

            self.entry_username = CTkEntry(self.menu_frame)
            self.entry_username.pack(pady=5, padx=10)
            self.entry_username.insert(0, self.username)

            self.save_button = CTkButton(self.menu_frame, text="Зберегти", command=self.change_username)
            self.save_button.pack(pady=10)

            if get_appearance_mode() == "Dark":
                theme_text = "Світла тема"
            else:
                theme_text = "Темна тема"

            self.theme_button = CTkButton(self.menu_frame, text=theme_text, command=self.toggle_theme)
            self.theme_button.pack(pady=10)

            self.tck_button = CTkButton(self.menu_frame, text="Викликати ТЦК", command=self.invoke_tck)
            self.tck_button.pack(pady=10)

    def show_menu(self):
        new_width = self.menu_frame.winfo_width() + self.speed_animate_menu
        self.menu_frame.configure(width=new_width)

        if self.is_show_menu and new_width < 200:
            self.after(10, self.show_menu)
        elif not self.is_show_menu and new_width > 30:
            self.after(10, self.show_menu)
        elif not self.is_show_menu and new_width <= 30:
            self.menu_frame.configure(width=30)
            if self.label: self.label.destroy()
            if self.entry_username: self.entry_username.destroy()
            if self.save_button: self.save_button.destroy()
            if self.theme_button: self.theme_button.destroy()
            if self.tck_button: self.tck_button.destroy()
        elif self.is_show_menu and new_width >= 200:
            self.menu_frame.configure(width=200)

    def change_username(self):
        new_name = self.entry_username.get().strip()
        if new_name and new_name != self.username:
            old_name = self.username
            self.username = new_name
            self.add_message(f"[SYSTEM] Ви змінили ім'я на: {self.username}")
            msg = f"SYSTEM@{old_name}@змінив(ла) ім'я на: {self.username}\n"
            self.send_data_to_server(msg)
            self.toggle_show_menu()

    def toggle_theme(self):
        current = get_appearance_mode()
        if current == "Dark":
            set_appearance_mode("light")
            self.add_message("[SYSTEM] Тема змінена на світлу")
            self.theme_button.configure(text="Темна тема")
        else:
            set_appearance_mode("dark")
            self.add_message("[SYSTEM] Тема змінена на темну")
            self.theme_button.configure(text="Світла тема")

    def add_message(self, text):
        def _add():
            self.chat_field.configure(state='normal')

            tag_name = "normal"
            if text.startswith("[SYSTEM]"):
                tag_name = "system_msg"
                self.chat_field.tag_config(tag_name, foreground="red")
            elif text.startswith(f"{self.username}:"):
                tag_name = "self_msg"
                self.chat_field.tag_config(tag_name, foreground="blue")
            else:
                tag_name = "other_msg"
                self.chat_field.tag_config(tag_name, foreground="black")

            self.chat_field.insert(END, text + '\n', tag_name)
            self.chat_field.configure(state='disable')
            self.chat_field.yview(END)

            with open("chat_history.txt", "a", encoding="utf-8") as f:
                f.write(text + '\n')

        self.after(0, _add)

    def send_data_to_server(self, data):
        try:
            self.sock.sendall(data.encode('utf-8'))
        except Exception as e:
            self.add_message(f"[SYSTEM] Помилка надсилання: {e}")

    def send_message(self):
        message = self.message_entry.get()
        if message:
            message = message.replace(":)", "😊").replace(":(", "😢").replace(":D", "😄").replace(";)", "😉")
            self.add_message(f"{self.username}: {message}")
            data = f"TEXT@{self.username}@{message}\n"
            self.send_data_to_server(data)
        self.message_entry.delete(0, END)

    def invoke_tck(self):
        self.add_tck_message("Вас бусифіковано!")
        self.message_entry.configure(state='disable')
        self.send_button.configure(state='disable')

    def add_tck_message(self, text):
        def _add():
            self.chat_field.configure(state='normal')
            tag_name = "tck_msg"
            self.chat_field.tag_config(tag_name, foreground="#006400")
            self.chat_field.insert(END, text + '\n', tag_name)
            self.chat_field.configure(state='disable')
            self.chat_field.yview(END)

            with open("chat_history.txt", "a", encoding="utf-8") as f:
                f.write(text + '\n')

        self.after(0, _add)

    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    self.add_message("[SYSTEM] Сервер закрив з'єднання.")
                    break
                buffer += chunk.decode('utf-8')

                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except Exception as e:
                self.add_message(f"[SYSTEM] Втрачено з'єднання: {e}")
                break
        self.sock.close()

    def handle_line(self, line):
        if not line:
            return

        parts = line.split("@", 2)
        msg_type = parts[0]

        if msg_type == "TEXT":
            if len(parts) >= 3:
                author = parts[1]
                message = parts[2]
                if author != self.username:
                    self.add_message(f"{author}: {message}")
            else:
                self.add_message(line)

        elif msg_type == "SYSTEM":
            if len(parts) >= 3:
                author = parts[1]
                message = parts[2]
                if author != self.username:
                    self.add_message(f"[SYSTEM] {author} {message}")
            else:
                self.add_message(line)
        else:
            self.add_message(line)


if __name__ == "__main__":
    win = MainWindow()
    win.mainloop()
