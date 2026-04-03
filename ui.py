import tkinter as tk
from tkinter import ttk
from pythonosc import udp_client
from emjoy import emjoys

VRCHAT_SEND_PORT = 9000

class VRChatEmojiSender:
    def __init__(self, root):
        self.root = root
        self.root.title("VRChat 表情轮盘")
        self.root.geometry("300x250")
        self.root.resizable(False, False)
        self.root.attributes('-topmost', True)
        self.client = udp_client.SimpleUDPClient("localhost", VRCHAT_SEND_PORT)
        self.current_page = 0
        self.setup_ui()
        
    def setup_ui(self):
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=10, padx=10, fill="x")
        
        repeat_label = tk.Label(
            control_frame, text="重复次数:", font=("Microsoft YaHei", 11)
        )
        repeat_label.pack(side="left", padx=(0, 5))
        
        self.repeat_count = tk.Spinbox(
            control_frame, from_=1, to=99, width=5, font=("Microsoft YaHei", 11)
        )
        self.repeat_count.pack(side="left")
        self.repeat_count.delete(0, "end")
        self.repeat_count.insert(0, "1")
        
        self.status_label = tk.Label(
            control_frame, text="就绪", font=("Microsoft YaHei", 10)
        )
        self.status_label.pack(side="right", padx=(10, 0))
        
        page_frame = tk.Frame(self.root)
        page_frame.pack(pady=5, padx=10, fill="x")
        
        self.page_label = tk.Label(
            page_frame, text="", font=("Microsoft YaHei", 11)
        )
        self.page_label.pack(side="left", padx=5)
        
        self.prev_button = tk.Button(
            page_frame,
            text="上一页",
            command=self.prev_page,
            font=("Microsoft YaHei", 10),
            width=8
        )
        self.prev_button.pack(side="left", padx=5)
        
        self.next_button = tk.Button(
            page_frame,
            text="下一页",
            command=self.next_page,
            font=("Microsoft YaHei", 10),
            width=8
        )
        self.next_button.pack(side="left", padx=5)

        self.setup_emoji_buttons()
        self.update_page()
        
    def setup_emoji_buttons(self):
        self.main_container = tk.Frame(self.root)
        self.main_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(self.main_container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.main_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>", self.on_frame_configure
        )
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.bind_mousewheel()
        
    def on_frame_configure(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
    def bind_mousewheel(self):
        def on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        def bind_wheel(widget):
            widget.bind("<MouseWheel>", on_mousewheel)
            for child in widget.winfo_children():
                bind_wheel(child)
        
        bind_wheel(self.scrollable_frame)
        self.canvas.bind("<MouseWheel>", on_mousewheel)
        
    def update_page(self):
        # 清除现有按钮
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
            
        # 获取当前页的表情
        page_keys = list(emjoys.keys())
        if self.current_page >= len(page_keys):
            self.current_page = len(page_keys) - 1
        
        if self.current_page < 0:
            self.current_page = 0
        
        if not page_keys:
            return
        
        current_page_key = page_keys[self.current_page]
        current_emojis = emjoys[current_page_key]
        
        # 更新分页标签
        self.page_label.config(text=f"第 {self.current_page + 1}/{len(page_keys)} 页")
        
        # 更新按钮状态
        self.prev_button.config(state="normal" if self.current_page > 0 else "disabled")
        self.next_button.config(state="normal" if self.current_page < len(page_keys) - 1 else "disabled")
        

        cols_per_row = 4
        row = 0
        col = 0
        
        for emoji_name, emoji_char in current_emojis.items():
            btn_text = f"{emoji_name}"
            btn = tk.Button(
                self.scrollable_frame,
                text=btn_text,
                command=lambda e=emoji_char: self.send_emoji(e),
                font=("Microsoft YaHei", 12),
            )
            btn.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            
            col += 1
            if col >= cols_per_row:
                col = 0
                row += 1
        
        # 配置网格权重，让按钮均匀分布
        for i in range(cols_per_row):
            self.scrollable_frame.grid_columnconfigure(i, weight=1)
            
        # 重置滚动条位置
        self.canvas.yview_moveto(0)
        
        # 更新滚动区域
        self.scrollable_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.update_page()
            
    def next_page(self):
        page_keys = list(emjoys.keys())
        if self.current_page < len(page_keys) - 1:
            self.current_page += 1
            self.update_page()
            
    def go_to_page(self, event=None):
        try:
            page_num = int(self.page_entry.get())
            page_keys = list(emjoys.keys())
            if 1 <= page_num <= len(page_keys):
                self.current_page = page_num - 1
                self.update_page()
                self.page_entry.delete(0, "end")
                self.status_label.config(text=f"跳转到第 {page_num} 页", fg="green")
                self.root.after(2000, self.reset_status)
            else:
                self.status_label.config(text=f"页码范围: 1-{len(page_keys)}", fg="red")
                self.root.after(2000, self.reset_status)
        except ValueError:
            self.status_label.config(text="请输入有效数字", fg="red")
            self.root.after(2000, self.reset_status)
            
    def send_emoji(self, emoji):
        try:
            repeat = int(self.repeat_count.get())
            if repeat < 1:
                repeat = 1
            elif repeat > 99:
                repeat = 99
            
            self.client.send_message("/chatbox/input", [emoji * repeat, True])
            
            if repeat == 1:
                status_text = f"已发送: {emoji}"
            else:
                status_text = f"已发送 {repeat} 次: {emoji}"
            
            self.status_label.config(text=status_text, fg="green")
            self.root.after(3000, self.reset_status)
            
        except ValueError:
            self.status_label.config(text="请输入数字", fg="red")
            self.root.after(2000, self.reset_status)
        except Exception as e:
            self.status_label.config(text=f"错误: {str(e)}", fg="red")
            self.root.after(2000, self.reset_status)
            
    def reset_status(self):
        self.status_label.config(text="就绪", fg="black")


def main():
    root = tk.Tk()
    app = VRChatEmojiSender(root)
    root.mainloop()


if __name__ == "__main__":
    main()