import customtkinter as ctk
from tkinter import filedialog, messagebox
import sys
import os
import threading
from hdfs_client import HDFSClient
from helpers import format_file_size, format_timestamp, build_full_path, normalize_path

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class FileBrowser:
    def __init__(self, host='localhost', port=9870, user='root'):
        self.client = HDFSClient(host, port, user)
        self.current_path = "/"
        self.navigation_history = ["/"]
        self.history_index = 0
        self.selected_file = None
        self.search_text = ""
        self.sort_column = "Name"
        self.sort_reverse = False
        self.appearance_mode = "dark"
        self.terminal_history = []
        self.terminal_history_index = -1
        
        self.root = ctk.CTk()
        self.root.title("HDFS Client")
        self.root.geometry("1400x850")
        self.root.minsize(1000, 600)
        
        self._create_header()
        self._create_navigation_toolbar()
        self._create_breadcrumb_and_search()
        self._create_file_list()
        self._create_status_bar()
        self._bind_shortcuts()
        self._load_directory(self.current_path)
    
    def _create_header(self):
        header_frame = ctk.CTkFrame(self.root, corner_radius=0, height=70, fg_color="#1a1a2e")
        header_frame.pack(side="top", fill="x")
        header_frame.pack_propagate(False)
        
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left", padx=20, pady=15)
        
        title_label = ctk.CTkLabel(title_frame, text="HDFS Client", 
                                   font=("Arial", 20, "bold"), text_color="#00d4ff")
        title_label.pack(anchor="w")
        
        subtitle_label = ctk.CTkLabel(title_frame, 
                                      text="Hadoop Distributed File System Manager",
                                      font=("Arial", 10), text_color="#888")
        subtitle_label.pack(anchor="w")
        
        right_controls = ctk.CTkFrame(header_frame, fg_color="transparent")
        right_controls.pack(side="right", padx=20, pady=15)
        
        connection_frame = ctk.CTkFrame(right_controls, fg_color="#2d2d44", corner_radius=8)
        connection_frame.pack(side="left", padx=(0, 10))
        
        status_indicator = ctk.CTkLabel(connection_frame, text="●", 
                                       text_color="#00ff88", font=("Arial", 16))
        status_indicator.pack(side="left", padx=(10, 5), pady=8)
        
        status_text = ctk.CTkLabel(connection_frame, text="Connected",
                                  font=("Arial", 11), text_color="#00ff88")
        status_text.pack(side="left", padx=(0, 10), pady=8)
        
        theme_btn = ctk.CTkButton(right_controls, text="Theme", width=80, height=40,
                                 font=("Arial", 11), command=self._toggle_theme)
        theme_btn.pack(side="left", padx=5)
    
    def _create_navigation_toolbar(self):
        toolbar = ctk.CTkFrame(self.root, corner_radius=0, height=60, fg_color="#16213e")
        toolbar.pack(side="top", fill="x")
        toolbar.pack_propagate(False)
        
        nav_buttons_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        nav_buttons_frame.pack(side="left", padx=15, pady=10)
        
        nav_buttons = [
            ("Home", self.go_home),
            ("Back", self.go_back),
            ("Forward", self.go_forward),
            ("Up", self.go_up),
            ("Refresh", self.refresh),
        ]
        
        for text, command in nav_buttons:
            btn = ctk.CTkButton(nav_buttons_frame, text=text, width=80, height=40,
                               font=("Arial", 11), command=command, corner_radius=8)
            btn.pack(side="left", padx=3)
        
        separator = ctk.CTkFrame(toolbar, width=2, height=40, fg_color="#444")
        separator.pack(side="left", padx=10, pady=10)
        
        action_buttons_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        action_buttons_frame.pack(side="left", padx=5, pady=10)
        
        action_buttons = [
            ("New Folder", self.create_folder, "#1e88e5"),
            ("Upload", self.upload_file, "#43a047"),
            ("Download", self.download_file, "#fb8c00"),
            ("Delete", self.delete_item, "#e53935"),
        ]
        
        for text, command, color in action_buttons:
            btn = ctk.CTkButton(action_buttons_frame, text=text, width=100, height=40,
                               font=("Arial", 11), command=command, fg_color=color,
                               hover_color=self._darken_color(color), corner_radius=8)
            btn.pack(side="left", padx=3)
    
    def _create_breadcrumb_and_search(self):
        container = ctk.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        container.pack(side="top", fill="x", padx=20, pady=(15, 10))
        
        breadcrumb_frame = ctk.CTkFrame(container, corner_radius=10, height=50)
        breadcrumb_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
        breadcrumb_frame.pack_propagate(False)
        
        path_label = ctk.CTkLabel(breadcrumb_frame, text="Path:", font=("Arial", 12, "bold"))
        path_label.pack(side="left", padx=(15, 10), pady=10)
        
        self.path_entry = ctk.CTkEntry(breadcrumb_frame, font=("Arial", 13), height=35,
                                       placeholder_text="Enter HDFS path...")
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 10), pady=10)
        self.path_entry.insert(0, "/")
        self.path_entry.bind('<Return>', lambda e: self._navigate_to_path(self.path_entry.get()))
        
        go_btn = ctk.CTkButton(breadcrumb_frame, text="Go", width=70, height=35,
                              fg_color="#2FA572", hover_color="#1F7A54", corner_radius=8)
        go_btn.configure(command=lambda: self._navigate_to_path(self.path_entry.get()))
        go_btn.pack(side="left", padx=(0, 10), pady=10)
        
        search_frame = ctk.CTkFrame(container, corner_radius=10, width=350, height=50)
        search_frame.pack(side="left", padx=(0, 0))
        search_frame.pack_propagate(False)
        
        search_label = ctk.CTkLabel(search_frame, text="Search:", font=("Arial", 11))
        search_label.pack(side="left", padx=(15, 5), pady=10)
        
        self.search_entry = ctk.CTkEntry(search_frame, font=("Arial", 12), height=35,
                                         placeholder_text="Search files...")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 5), pady=10)
        self.search_entry.bind('<KeyRelease>', lambda e: self._filter_files())
        
        clear_btn = ctk.CTkButton(search_frame, text="Clear", width=60, height=35,
                                 fg_color="#444", hover_color="#666", corner_radius=8,
                                 command=self._clear_search)
        clear_btn.pack(side="left", padx=(0, 10), pady=10)
    
    def _create_file_list(self):
        list_container = ctk.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        list_container.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        list_frame = ctk.CTkFrame(list_container, corner_radius=12)
        list_frame.pack(fill="both", expand=True)
        
        self.headers = ["Name", "Type", "Size", "Owner", "Modified"]
        self.header_widths = [450, 120, 130, 130, 200]
        
        header_frame = ctk.CTkFrame(list_frame, fg_color="#0f3460", corner_radius=0, height=45)
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        for i, (header, width) in enumerate(zip(self.headers, self.header_widths)):
            btn = ctk.CTkButton(header_frame, text=header + " ▼", width=width,
                               font=("Arial", 13, "bold"), fg_color="transparent",
                               hover_color="#1a4870", anchor="w", corner_radius=0,
                               command=lambda h=header: self._sort_by_column(h))
            btn.pack(side="left", padx=5, pady=5)
        
        self.scrollable_frame = ctk.CTkScrollableFrame(list_frame, corner_radius=0,
                                                       fg_color="transparent")
        self.scrollable_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.file_widgets = []
        self.all_files_data = []
        
        self.empty_state = ctk.CTkLabel(self.scrollable_frame,
                                       text="This directory is empty",
                                       font=("Arial", 16), text_color="#666")
        self.empty_state.pack(expand=True, pady=100)
        self.empty_state.pack_forget()
    
    def _create_status_bar(self):
        status_frame = ctk.CTkFrame(self.root, corner_radius=0, height=40, fg_color="#16213e")
        status_frame.pack(side="bottom", fill="x")
        status_frame.pack_propagate(False)
        
        self.status_path_label = ctk.CTkLabel(status_frame, text="Path: /",
                                             font=("Arial", 10), anchor="w")
        self.status_path_label.pack(side="left", padx=15, pady=10)
        
        separator1 = ctk.CTkFrame(status_frame, width=2, height=25, fg_color="#444")
        separator1.pack(side="left", padx=5)
        
        self.status_items_label = ctk.CTkLabel(status_frame, text="Items: 0",
                                              font=("Arial", 10))
        self.status_items_label.pack(side="left", padx=10, pady=10)
        
        separator2 = ctk.CTkFrame(status_frame, width=2, height=25, fg_color="#444")
        separator2.pack(side="left", padx=5)
        
        self.status_selected_label = ctk.CTkLabel(status_frame, text="Selected: 0",
                                                 font=("Arial", 10))
        self.status_selected_label.pack(side="left", padx=10, pady=10)
        
        separator3 = ctk.CTkFrame(status_frame, width=2, height=25, fg_color="#444")
        separator3.pack(side="left", padx=5)
        
        self.status_message_label = ctk.CTkLabel(status_frame, text="Ready",
                                                font=("Arial", 10), text_color="#00d4ff")
        self.status_message_label.pack(side="left", padx=10, pady=10, fill="x", expand=True)
        
        terminal_btn = ctk.CTkButton(status_frame, text="Terminal", width=100, height=30,
                                     fg_color="#1e88e5", hover_color="#1565c0",
                                     command=self.show_terminal)
        terminal_btn.pack(side="right", padx=10, pady=5)
    
    def _bind_shortcuts(self):
        self.root.bind('<F5>', lambda e: self.refresh())
        self.root.bind('<Delete>', lambda e: self.delete_item())
        self.root.bind('<Control-f>', lambda e: self.search_entry.focus())
        self.root.bind('<Alt-Left>', lambda e: self.go_back())
        self.root.bind('<Alt-Right>', lambda e: self.go_forward())
        self.root.bind('<Alt-Up>', lambda e: self.go_up())
    
    def _load_directory(self, path):
        for widget in self.file_widgets:
            widget.destroy()
        self.file_widgets.clear()
        self.all_files_data.clear()
        
        self.current_path = normalize_path(path)
        self.path_entry.delete(0, "end")
        self.path_entry.insert(0, self.current_path)
        
        try:
            self.status_message_label.configure(text="Loading " + path + "...",
                                               text_color="#ffa726")
            self.root.update()
            
            files = self.client.list_directory(self.current_path)
            self.all_files_data = files
            
            if not files:
                self.empty_state.pack(expand=True, pady=100)
            else:
                self.empty_state.pack_forget()
                self._display_files(files)
            
            self.status_path_label.configure(text="Path: " + self.current_path)
            self.status_items_label.configure(text="Items: " + str(len(files)))
            self.status_selected_label.configure(text="Selected: 0")
            self.status_message_label.configure(text="Loaded " + str(len(files)) + " items",
                                               text_color="#00ff88")
            self.selected_file = None
        
        except Exception as error:
            messagebox.showerror("Error", "Failed to load directory:\n" + str(error))
            self.status_message_label.configure(text="Error loading directory",
                                               text_color="#ff5252")
    
    def _display_files(self, files):
        for widget in self.file_widgets:
            widget.destroy()
        self.file_widgets.clear()
        
        fg_color = "#f0f0f0" if self.appearance_mode == "light" else "#2a2a3e"
        text_color = "#000000" if self.appearance_mode == "light" else "#ffffff"
        hover_color = "#e0e0e0" if self.appearance_mode == "light" else "#3a3a4e"
        
        for file_info in files:
            name = file_info['pathSuffix']
            is_dir = file_info['type'] == 'DIRECTORY'
            file_type = "Folder" if is_dir else "File"
            size = format_file_size(file_info.get('length', 0)) if not is_dir else '-'
            owner = file_info.get('owner', '-')
            modified = format_timestamp(file_info['modificationTime'])
            
            file_frame = ctk.CTkFrame(self.scrollable_frame, corner_radius=8,
                                     fg_color=fg_color, height=45, cursor="hand2")
            file_frame.pack(fill="x", pady=1, padx=2)
            file_frame.pack_propagate(False)
            
            name_lbl = ctk.CTkLabel(file_frame, text=name, font=("Arial", 11),
                                   width=self.header_widths[0], anchor="w",
                                   text_color=text_color)
            name_lbl.pack(side="left", padx=10)
            
            type_lbl = ctk.CTkLabel(file_frame, text=file_type, font=("Arial", 11),
                                   width=self.header_widths[1], anchor="w",
                                   text_color=text_color)
            type_lbl.pack(side="left", padx=5)
            
            size_lbl = ctk.CTkLabel(file_frame, text=size, font=("Arial", 11),
                                   width=self.header_widths[2], anchor="w",
                                   text_color=text_color)
            size_lbl.pack(side="left", padx=5)
            
            owner_lbl = ctk.CTkLabel(file_frame, text=owner, font=("Arial", 11),
                                    width=self.header_widths[3], anchor="w",
                                    text_color=text_color)
            owner_lbl.pack(side="left", padx=5)
            
            modified_lbl = ctk.CTkLabel(file_frame, text=modified, font=("Arial", 11),
                                       width=self.header_widths[4], anchor="w",
                                       text_color=text_color)
            modified_lbl.pack(side="left", padx=5)
            
            file_frame.bind("<Double-Button-1>",
                           lambda e, n=name, t=file_info['type']: self._on_double_click(n, t))
            file_frame.bind("<Button-1>", lambda e, f=file_frame: self._select_file(f))
            file_frame.bind("<Button-3>", lambda e, f=file_frame: self._show_context_menu(e, f))
            
            for child in file_frame.winfo_children():
                child.bind("<Double-Button-1>",
                          lambda e, n=name, t=file_info['type']: self._on_double_click(n, t))
                child.bind("<Button-1>", lambda e, f=file_frame: self._select_file(f))
                child.bind("<Button-3>", lambda e, f=file_frame: self._show_context_menu(e, f))
            
            file_frame.file_name = name
            file_frame.file_type = file_info['type']
            self.file_widgets.append(file_frame)
    
    def _select_file(self, file_frame):
        fg_color = "#f0f0f0" if self.appearance_mode == "light" else "#2a2a3e"
        selected_color = "#b3d9ff" if self.appearance_mode == "light" else "#1a4870"
        
        for widget in self.file_widgets:
            widget.configure(fg_color=fg_color)
        file_frame.configure(fg_color=selected_color)
        self.selected_file = file_frame
        self.status_selected_label.configure(text="Selected: 1")
    
    def _on_double_click(self, name, file_type):
        if file_type == 'DIRECTORY':
            new_path = build_full_path(self.current_path, name)
            self._navigate_to_path(new_path)
    
    def _navigate_to_path(self, path):
        if self.history_index < len(self.navigation_history) - 1:
            self.navigation_history = self.navigation_history[:self.history_index + 1]
        
        if not self.navigation_history or self.navigation_history[-1] != path:
            self.navigation_history.append(path)
            self.history_index = len(self.navigation_history) - 1
        
        self._load_directory(path)
    
    def _show_context_menu(self, event, file_frame):
        self._select_file(file_frame)
        
        context_menu = ctk.CTkToplevel(self.root)
        context_menu.geometry("180x200+" + str(event.x_root) + "+" + str(event.y_root))
        context_menu.overrideredirect(True)
        
        ctk.CTkButton(context_menu, text="Open", anchor="w",
                     command=lambda: [self._on_double_click(file_frame.file_name, file_frame.file_type),
                                     context_menu.destroy()]).pack(fill="x", padx=5, pady=2)
        ctk.CTkButton(context_menu, text="Download", anchor="w",
                     command=lambda: [self.download_file(), context_menu.destroy()]).pack(fill="x", padx=5, pady=2)
        ctk.CTkButton(context_menu, text="Rename", anchor="w",
                     command=lambda: [self.rename_item(), context_menu.destroy()]).pack(fill="x", padx=5, pady=2)
        ctk.CTkButton(context_menu, text="Delete", anchor="w", fg_color="#e53935",
                     command=lambda: [self.delete_item(), context_menu.destroy()]).pack(fill="x", padx=5, pady=2)
        
        self.root.bind("<Button-1>", lambda e: context_menu.destroy(), add="+")
    
    def _filter_files(self):
        search_term = self.search_entry.get().lower()
        if not search_term:
            self._display_files(self.all_files_data)
            self.status_items_label.configure(text="Items: " + str(len(self.all_files_data)))
            return
        
        filtered = [f for f in self.all_files_data if search_term in f['pathSuffix'].lower()]
        self._display_files(filtered)
        self.status_items_label.configure(text="Items: " + str(len(filtered)) + 
                                         " (filtered from " + str(len(self.all_files_data)) + ")")
    
    def _clear_search(self):
        self.search_entry.delete(0, "end")
        self._filter_files()
    
    def _sort_by_column(self, column):
        if self.sort_column == column:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_column = column
            self.sort_reverse = False
        
        sort_key_map = {
            "Name": lambda x: x['pathSuffix'].lower(),
            "Type": lambda x: x['type'],
            "Size": lambda x: x.get('length', 0),
            "Owner": lambda x: x.get('owner', ''),
            "Modified": lambda x: x['modificationTime']
        }
        
        self.all_files_data.sort(key=sort_key_map[column], reverse=self.sort_reverse)
        self._filter_files()
    
    def _toggle_theme(self):
        self.appearance_mode = "light" if self.appearance_mode == "dark" else "dark"
        ctk.set_appearance_mode(self.appearance_mode)
        
        if self.appearance_mode == "light":
            for widget in self.file_widgets:
                widget.configure(fg_color="#f0f0f0")
                for child in widget.winfo_children():
                    if isinstance(child, ctk.CTkLabel):
                        child.configure(text_color="#000000")
        else:
            for widget in self.file_widgets:
                widget.configure(fg_color="#2a2a3e")
                for child in widget.winfo_children():
                    if isinstance(child, ctk.CTkLabel):
                        child.configure(text_color="#ffffff")
    
    def _show_settings(self):
        settings_win = ctk.CTkToplevel(self.root)
        settings_win.title("Settings")
        settings_win.geometry("400x300")
        
        ctk.CTkLabel(settings_win, text="⚙️ Settings", font=("Arial", 20, "bold")).pack(pady=20)
        ctk.CTkLabel(settings_win, text="Connection: " + self.client.host + ":" +
                    str(self.client.port), font=("Arial", 12)).pack(pady=10)
        ctk.CTkLabel(settings_win, text="User: " + self.client.user,
                    font=("Arial", 12)).pack(pady=10)
    
    def _create_tooltip(self, widget, text):
        pass
    
    def _darken_color(self, color):
        return color
    
    def go_home(self):
        self._navigate_to_path("/")
    
    def go_back(self):
        if self.history_index > 0:
            self.history_index -= 1
            self._load_directory(self.navigation_history[self.history_index])
    
    def go_forward(self):
        if self.history_index < len(self.navigation_history) - 1:
            self.history_index += 1
            self._load_directory(self.navigation_history[self.history_index])
    
    def go_up(self):
        if self.current_path == "/":
            return
        parent = "/".join(self.current_path.rstrip('/').split('/')[:-1]) or "/"
        self._navigate_to_path(parent)
    
    def refresh(self):
        self._load_directory(self.current_path)
    
    def create_folder(self):
        dialog = ctk.CTkInputDialog(text="Enter folder name:", title="Create New Folder")
        folder_name = dialog.get_input()
        if not folder_name:
            return
        try:
            new_path = build_full_path(self.current_path, folder_name)
            success = self.client.create_directory(new_path)
            if success:
                self.refresh()
                self.status_message_label.configure(text="Created: " + folder_name,
                                                   text_color="#00ff88")
            else:
                messagebox.showerror("Error", "Failed to create folder")
        except Exception as error:
            messagebox.showerror("Error", "Failed to create folder:\n" + str(error))
    
    def upload_file(self):
        local_file = filedialog.askopenfilename(parent=self.root)
        if not local_file:
            return
        filename = os.path.basename(local_file)
        hdfs_path = build_full_path(self.current_path, filename)
        
        def upload_worker():
            try:
                self.status_message_label.configure(text="Uploading " + filename + "...",
                                                   text_color="#ffa726")
                self.client.upload_file(local_file, hdfs_path)
                self.root.after(0, lambda: self.refresh())
                self.root.after(0, lambda: self.status_message_label.configure(
                    text="Uploaded: " + filename, text_color="#00ff88"))
            except Exception as error:
                self.root.after(0, lambda: messagebox.showerror("Error",
                    "Upload failed:\n" + str(error)))
        
        threading.Thread(target=upload_worker, daemon=True).start()
    
    def download_file(self):
        if not self.selected_file:
            messagebox.showwarning("Warning", "Select a file to download")
            return
        if self.selected_file.file_type == 'DIRECTORY':
            messagebox.showwarning("Warning", "Cannot download directory")
            return
        
        filename = self.selected_file.file_name
        local_file = filedialog.asksaveasfilename(initialfile=filename)
        if not local_file:
            return
        
        hdfs_path = build_full_path(self.current_path, filename)
        
        def download_worker():
            try:
                self.status_message_label.configure(text="Downloading " + filename + "...",
                                                   text_color="#ffa726")
                self.client.download_file(hdfs_path, local_file)
                self.root.after(0, lambda: self.status_message_label.configure(
                    text="Downloaded: " + filename, text_color="#00ff88"))
            except Exception as error:
                self.root.after(0, lambda: messagebox.showerror("Error",
                    "Download failed:\n" + str(error)))
        
        threading.Thread(target=download_worker, daemon=True).start()
    
    def delete_item(self):
        if not self.selected_file:
            messagebox.showwarning("Warning", "Select an item to delete")
            return
        
        name = self.selected_file.file_name
        item_type = "folder" if self.selected_file.file_type == 'DIRECTORY' else "file"
        
        confirm_win = ctk.CTkToplevel(self.root)
        confirm_win.title("Confirm Delete")
        confirm_win.geometry("400x200")
        confirm_win.grab_set()
        
        ctk.CTkLabel(confirm_win, text="Warning", font=("Arial", 16, "bold")).pack(pady=15)
        ctk.CTkLabel(confirm_win, text="Delete " + item_type + "?",
                    font=("Arial", 14)).pack(pady=5)
        ctk.CTkLabel(confirm_win, text=name, font=("Arial", 12),
                    text_color="#888").pack(pady=5)
        
        btn_frame = ctk.CTkFrame(confirm_win, fg_color="transparent")
        btn_frame.pack(pady=15)
        
        def confirm_delete():
            confirm_win.destroy()
            try:
                is_dir = self.selected_file.file_type == 'DIRECTORY'
                hdfs_path = build_full_path(self.current_path, name)
                success = self.client.delete(hdfs_path, recursive=is_dir)
                if success:
                    self.refresh()
                    self.status_message_label.configure(text="Deleted: " + name,
                                                       text_color="#00ff88")
                else:
                    messagebox.showerror("Error", "Failed to delete item")
            except Exception as error:
                messagebox.showerror("Error", "Failed to delete:\n" + str(error))
        
        ctk.CTkButton(btn_frame, text="Cancel", width=100,
                     command=confirm_win.destroy).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Delete", width=100, fg_color="#e53935",
                     hover_color="#c62828", command=confirm_delete).pack(side="left", padx=5)
    
    def rename_item(self):
        if not self.selected_file:
            messagebox.showwarning("Warning", "Select an item to rename")
            return
        
        old_name = self.selected_file.file_name
        dialog = ctk.CTkInputDialog(text="Rename '" + old_name + "' to:", title="Rename Item")
        new_name = dialog.get_input()
        
        if not new_name or new_name == old_name:
            return
        
        try:
            src = build_full_path(self.current_path, old_name)
            dst = build_full_path(self.current_path, new_name)
            success = self.client.rename(src, dst)
            if success:
                self.refresh()
                self.status_message_label.configure(text="Renamed: " + old_name + " → " + new_name,
                                                   text_color="#00ff88")
            else:
                messagebox.showerror("Error", "Failed to rename item")
        except Exception as error:
            messagebox.showerror("Error", "Failed to rename:\n" + str(error))
    
    def show_terminal(self):
        import tkinter as tk
        terminal_win = tk.Toplevel(self.root)
        terminal_win.title("HDFS Terminal")
        terminal_win.geometry("1000x650")
        terminal_win.configure(bg='#1a1a2e')
        
        header = tk.Frame(terminal_win, bg='#16213e', height=50)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text="Hadoop Ecosystem Terminal - Docker namenode", font=('Arial', 14, 'bold'),
                bg='#16213e', fg='#00d4ff').pack(side='left', padx=15, pady=10)
        
        help_text = "Full Hadoop Ecosystem: HDFS, YARN, MapReduce, Hive, Pig, Spark, HBase"
        tk.Label(header, text=help_text, font=('Arial', 9),
                bg='#16213e', fg='#888').pack(side='left', padx=10, pady=10)
        
        output_frame = tk.Frame(terminal_win, bg='#0d1117')
        output_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(output_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.terminal_output = tk.Text(output_frame, wrap='word',
                                       yscrollcommand=scrollbar.set,
                                       bg='#0d1117', fg='#00ff88',
                                       font=('Consolas', 11),
                                       insertbackground='#00ff88',
                                       selectbackground='#1f3a5f',
                                       relief='flat', bd=0)
        self.terminal_output.pack(fill='both', expand=True)
        scrollbar.config(command=self.terminal_output.yview)
        
        welcome_text = "╔═══════════════════════════════════════════════════════════════╗\n"
        welcome_text += "║   Hadoop Ecosystem Terminal - Docker namenode Container      ║\n"
        welcome_text += "╚═══════════════════════════════════════════════════════════════╝\n\n"
        welcome_text += "Connected to: namenode container\n"
        welcome_text += "User: root\n"
        welcome_text += "Available: HDFS, YARN, MapReduce, Hive, Pig, Spark, HBase\n\n"
        welcome_text += "💡 Use UP/DOWN arrows to navigate command history\n"
        welcome_text += "Type 'help' for command examples or any bash/hadoop command\n"
        welcome_text += "Examples: hdfs dfs -ls / | yarn application -list | hive --version\n\n"
        self.terminal_output.insert('end', welcome_text)
        
        input_frame = tk.Frame(terminal_win, bg='#16213e', height=50)
        input_frame.pack(fill='x', padx=10, pady=(0, 10))
        input_frame.pack_propagate(False)
        
        tk.Label(input_frame, text="root@namenode:/#", font=('Consolas', 12, 'bold'),
                bg='#16213e', fg='#4ade80').pack(side='left', padx=(10, 5), pady=10)
        
        self.terminal_input = tk.Entry(input_frame, font=('Consolas', 11),
                                       bg='#0d1117', fg='#00ff88',
                                       insertbackground='#00ff88',
                                       relief='flat', bd=0)
        self.terminal_input.pack(side='left', fill='x', expand=True, padx=5, pady=10)
        self.terminal_input.focus()
        
        exec_btn = tk.Button(input_frame, text="Execute", font=('Arial', 10, 'bold'),
                            bg='#2FA572', fg='white', relief='flat',
                            activebackground='#1F7A54', activeforeground='white',
                            command=self.execute_terminal_command, cursor='hand2')
        exec_btn.pack(side='right', padx=10, pady=10)
        
        self.terminal_input.bind('<Return>', lambda e: self.execute_terminal_command())
        self.terminal_input.bind('<Up>', lambda e: self._terminal_history_up())
        self.terminal_input.bind('<Down>', lambda e: self._terminal_history_down())
        self.terminal_window = terminal_win
        self.terminal_history = []
        self.terminal_history_index = -1
        
        self.terminal_output.tag_config('command', foreground='#00d4ff')
        self.terminal_output.tag_config('error', foreground='#ff5252')
        self.terminal_output.tag_config('success', foreground='#00ff88')
    
    def execute_terminal_command(self):
        import subprocess
        command = self.terminal_input.get().strip()
        if not command:
            return
        
        if command and (not self.terminal_history or self.terminal_history[-1] != command):
            self.terminal_history.append(command)
        self.terminal_history_index = len(self.terminal_history)
        
        self.terminal_output.insert('end', "root@namenode:/# " + command + "\n", 'command')
        self.terminal_input.delete(0, 'end')
        
        if command.lower() == 'clear':
            self.terminal_output.delete(1.0, 'end')
            welcome_text = "╔═══════════════════════════════════════════════════════════════╗\n"
            welcome_text += "║   Hadoop Ecosystem Terminal - Docker namenode Container      ║\n"
            welcome_text += "╚═══════════════════════════════════════════════════════════════╝\n\n"
            self.terminal_output.insert('end', welcome_text)
            self.terminal_output.see('end')
            return
        
        if command.lower() == 'exit':
            self.terminal_window.destroy()
            return
        
        if command.lower() == 'help':
            help_text = """
╔═══════════════════════════════════════════════════════════════════════╗
║                    HADOOP COMMANDS - AVAILABLE IN YOUR CONTAINER      ║
╚═══════════════════════════════════════════════════════════════════════╝

✅ INSTALLED: HDFS, YARN, MapReduce, Hadoop Core
❌ NOT INSTALLED: Hive, Pig, Spark, HBase (can be added later)

📁 HDFS COMMANDS (Hadoop Distributed File System):
─────────────────────────────────────────────────────────────────────────
  hdfs dfs -ls /                           List directory
  hdfs dfs -ls -R /                        List recursively
  hdfs dfs -ls -h /                        Human-readable sizes
  hdfs dfs -mkdir /folder                  Create directory
  hdfs dfs -mkdir -p /a/b/c                Create with parents
  hdfs dfs -put localfile /path            Upload file to HDFS
  hdfs dfs -get /hdfs/file local           Download from HDFS
  hdfs dfs -cat /file.txt                  View file content
  hdfs dfs -tail /file.txt                 View last 1KB
  hdfs dfs -rm /file.txt                   Delete file
  hdfs dfs -rm -r /folder                  Delete folder recursively
  hdfs dfs -mv /src /dst                   Move/rename
  hdfs dfs -cp /src /dst                   Copy within HDFS
  hdfs dfs -du -h /                        Disk usage
  hdfs dfs -df -h /                        Filesystem capacity
  hdfs dfs -chmod 755 /file                Change permissions
  hdfs dfs -chown user:group /file         Change owner
  hdfs dfs -setrep 3 /file                 Set replication factor
  hdfs dfs -stat "%n %b %r" /file          File stats (name, size, replication)
  hdfs dfs -touchz /newfile                Create empty file
  hdfs dfs -count /folder                  Count dirs/files/bytes

HDFS ADMIN COMMANDS:
─────────────────────────────────────────────────────────────────────────
  hdfs dfsadmin -report                    Cluster health report
  hdfs dfsadmin -safemode get              Check safe mode status
  hdfs dfsadmin -safemode leave            Leave safe mode
  hdfs fsck /                              Filesystem check
  hdfs fsck / -files -blocks -locations    Detailed check
  hdfs getconf -confKey dfs.replication    Get config value
  hdfs getconf -namenodes                  List namenodes

🧵 YARN COMMANDS (Resource Manager):
─────────────────────────────────────────────────────────────────────────
  yarn application -list                   List all applications
  yarn application -list -appStates ALL    All application states
  yarn application -status <app_id>        Application details
  yarn application -kill <app_id>          Kill application
  yarn node -list                          List cluster nodes
  yarn node -status <node_id>              Node details
  yarn logs -applicationId <app_id>        View application logs
  yarn version                             YARN version

🗺️  MAPREDUCE COMMANDS:
─────────────────────────────────────────────────────────────────────────
Run MapReduce Examples:
  
  JAR Location: /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar
  
  hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar wordcount /input /output
  
  hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar pi 10 1000
  
  hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar terasort /in /out

List Available Examples:
  hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar

Job Management:
  mapred job -list                         List MapReduce jobs
  mapred job -status <job_id>              Job status
  mapred job -kill <job_id>                Kill job

🐘 HADOOP GENERAL:
─────────────────────────────────────────────────────────────────────────
  hadoop version                           Hadoop version info
  hadoop fs -ls /                          HDFS commands (alias for hdfs dfs)
  hadoop classpath                         Java classpath
  jps                                      List Java processes

🐧 LINUX SYSTEM COMMANDS:
─────────────────────────────────────────────────────────────────────────
File Operations:
  ls, cd, pwd, mkdir, rm, cp, mv, touch, cat, head, tail, more, less
  
Text Processing:
  grep, sed, awk, cut, sort, uniq, wc, diff, tr
  
System Info:
  ps aux                                   All processes
  top -n 1                                 CPU/memory usage
  df -h                                    Disk space
  du -h /path                              Directory size
  free -m                                  Memory usage
  date                                     Current date/time
  whoami                                   Current user
  hostname                                 Container hostname
  
Search:
  find / -name "*.txt"                     Find files
  find / -type f -size +100M               Large files
  
Pipes & Redirects:
  hdfs dfs -cat /file | grep "error"       Search in HDFS file
  hdfs dfs -cat /file | sort | uniq -c     Count unique lines
  hdfs dfs -cat /file | head -20           First 20 lines
  hdfs dfs -ls / > /tmp/list.txt           Save output to file

🔧 TERMINAL COMMANDS:
─────────────────────────────────────────────────────────────────────────
  clear                                    Clear terminal screen
  exit                                     Close terminal
  help                                     Show this help
  ⬆️  UP arrow                              Previous command
  ⬇️  DOWN arrow                            Next command

💡 QUICK EXAMPLES:
─────────────────────────────────────────────────────────────────────────
1. Check cluster status:
   jps
   hdfs dfsadmin -report

2. Upload file and run word count:
   echo "hello world hello" > /tmp/test.txt
   hdfs dfs -put /tmp/test.txt /input/
   hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar wordcount /input /output
   hdfs dfs -cat /output/part-r-00000

3. View results sorted by frequency:
   hdfs dfs -cat /output/part-r-00000 | sort -k2 -nr | head -20

4. Check disk usage:
   hdfs dfs -du -h /

5. Test HDFS operations:
   hdfs dfs -mkdir /test_$(date +%s)
   hdfs dfs -ls /

📌 NOTES:
─────────────────────────────────────────────────────────────────────────
• Your container has: Hadoop 3.2.1 with HDFS, YARN, MapReduce
• Commands like 'start-dfs.sh' don't work (services already running via Docker)
• Use 'jps' to see running Java processes (NameNode, DataNode)
• To add Hive/Spark/HBase, you need different Docker images

"""
            self.terminal_output.insert('end', help_text)
            self.terminal_output.see('end')
            self.terminal_output.see('end')
            return
        
        try:
            result = subprocess.run(
                ['docker', 'exec', 'namenode', 'bash', '-c', command],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.stdout:
                self.terminal_output.insert('end', result.stdout)
            
            if result.stderr:
                self.terminal_output.insert('end', result.stderr, 'error')
            
            if result.returncode != 0 and not result.stderr and not result.stdout:
                self.terminal_output.insert('end', f"Command exited with code {result.returncode}\n", 'error')
            
            self.terminal_output.insert('end', "\n")
            
        except subprocess.TimeoutExpired:
            self.terminal_output.insert('end', "Error: Command timed out (30s limit)\n\n", 'error')
        except FileNotFoundError:
            self.terminal_output.insert('end', "Error: Docker not found. Make sure Docker is installed and running.\n\n", 'error')
        except Exception as e:
            self.terminal_output.insert('end', f"Error: {str(e)}\n\n", 'error')
        
        self.terminal_output.see('end')
        
    def _old_execute_terminal_command(self):
        import subprocess
        command = self.terminal_input.get().strip()
        if not command:
            return
        
        self.terminal_output.insert('end', "root@namenode:/# " + command + "\n", 'command')
        self.terminal_input.delete(0, 'end')
        
        try:
            parts = command.split()
            cmd = parts[0].lower()
            
            if cmd == 'help':
                help_text = """
Real Docker Terminal - Execute any bash command in namenode container

Examples:
  hdfs dfs -ls /                              - List HDFS root
  hdfs dfs -mkdir /newfolder                  - Create HDFS directory
  hdfs dfs -put /tmp/file.txt /               - Upload file to HDFS
  hdfs dfs -get /file.txt /tmp/               - Download from HDFS
  hdfs dfs -cat /file.txt                     - View file content
  hdfs dfs -rm -r /folder                     - Delete folder
  
  ls /tmp                                     - List container directory
  pwd                                         - Print working directory
  whoami                                      - Current user
  df -h                                       - Disk space
  ps aux                                      - Running processes
  
  hadoop jar /path/to/jar wordcount /in /out  - Run MapReduce
  
  clear                                       - Clear terminal
  exit                                        - Close terminal

Note: All commands run directly in the Docker namenode container.
"""
                self.terminal_output.insert('end', help_text + "\n")
            
            elif cmd == 'pwd':
                self.terminal_output.insert('end', self.current_path + "\n\n")
            
            elif cmd == 'cd':
                if len(parts) < 2:
                    self.terminal_output.insert('end', "Usage: cd <path>\n\n", 'error')
                else:
                    new_path = parts[1]
                    if not new_path.startswith('/'):
                        new_path = build_full_path(self.current_path, new_path)
                    try:
                        self.client.list_directory(new_path)
                        self._navigate_to_path(new_path)
                        self.terminal_output.insert('end', "Changed to " + new_path + "\n\n", 'success')
                    except Exception as e:
                        self.terminal_output.insert('end', "Error: " + str(e) + "\n\n", 'error')
            
            elif cmd == 'ls':
                path = parts[1] if len(parts) > 1 else self.current_path
                if not path.startswith('/'):
                    path = build_full_path(self.current_path, path)
                try:
                    files = self.client.list_directory(path)
                    if not files:
                        self.terminal_output.insert('end', "Empty directory\n\n")
                    else:
                        self.terminal_output.insert('end', "{:<10} {:<15} {:<30}\n".format('Type', 'Size', 'Name'))
                        self.terminal_output.insert('end', "-" * 60 + "\n")
                        for f in files:
                            ftype = "DIR" if f['type'] == 'DIRECTORY' else "FILE"
                            size = format_file_size(f.get('length', 0)) if f['type'] == 'FILE' else '-'
                            name = f['pathSuffix']
                            self.terminal_output.insert('end', "{:<10} {:<15} {:<30}\n".format(ftype, size, name))
                        self.terminal_output.insert('end', "\nTotal: " + str(len(files)) + " items\n\n")
                except Exception as e:
                    self.terminal_output.insert('end', "Error: " + str(e) + "\n", 'error')
                    self.terminal_output.insert('end', "Recommendation: Path '" + path + "' does not exist.\n", 'warning')
                    self.terminal_output.insert('end', "Try 'ls /' to list root directory or 'pwd' to see current path.\n\n", 'warning')
            
            elif cmd == 'mkdir':
                if len(parts) < 2:
                    self.terminal_output.insert('end', "Usage: mkdir <path>\n", 'error')
                    self.terminal_output.insert('end', "Example: mkdir /newfolder  or  mkdir testdir\n\n", 'warning')
                else:
                    path = parts[1]
                    if not path.startswith('/'):
                        path = build_full_path(self.current_path, path)
                    try:
                        success = self.client.create_directory(path)
                        if success:
                            self.terminal_output.insert('end', "Created: " + path + "\n\n", 'success')
                            self.refresh()
                        else:
                            self.terminal_output.insert('end', "Failed to create directory\n", 'error')
                            self.terminal_output.insert('end', "Recommendation: Directory may already exist. Use 'ls' to check.\n\n", 'warning')
                    except Exception as e:
                        self.terminal_output.insert('end', "Error: " + str(e) + "\n", 'error')
                        if "already exists" in str(e).lower():
                            self.terminal_output.insert('end', "Recommendation: Directory already exists. Choose a different name.\n\n", 'warning')
                        else:
                            self.terminal_output.insert('end', "Recommendation: Check parent directory exists with 'ls'\n\n", 'warning')
            
            elif cmd == 'rm':
                recursive = False
                if len(parts) > 1 and parts[1] == '-r':
                    recursive = True
                    path = parts[2] if len(parts) > 2 else None
                else:
                    path = parts[1] if len(parts) > 1 else None
                
                if not path:
                    self.terminal_output.insert('end', "Usage: rm [-r] <path>\n", 'error')
                    self.terminal_output.insert('end', "Examples:\n", 'warning')
                    self.terminal_output.insert('end', "  rm /file.txt      - Delete file\n", 'warning')
                    self.terminal_output.insert('end', "  rm -r /folder     - Delete folder recursively\n\n", 'warning')
                else:
                    if not path.startswith('/'):
                        path = build_full_path(self.current_path, path)
                    try:
                        success = self.client.delete(path, recursive=recursive)
                        if success:
                            self.terminal_output.insert('end', "Deleted: " + path + "\n\n", 'success')
                            self.refresh()
                        else:
                            self.terminal_output.insert('end', "Failed to delete\n", 'error')
                            self.terminal_output.insert('end', "Recommendation: If deleting a directory, use 'rm -r <path>'\n\n", 'warning')
                    except Exception as e:
                        self.terminal_output.insert('end', "Error: " + str(e) + "\n", 'error')
                        if "directory" in str(e).lower():
                            self.terminal_output.insert('end', "Recommendation: Use 'rm -r " + path + "' to delete directory.\n\n", 'warning')
                        else:
                            self.terminal_output.insert('end', "Recommendation: Path may not exist. Use 'ls' to verify.\n\n", 'warning')
            
            elif cmd == 'cat':
                if len(parts) < 2:
                    self.terminal_output.insert('end', "Usage: cat <path>\n", 'error')
                    self.terminal_output.insert('end', "Example: cat /file.txt\n\n", 'warning')
                else:
                    path = parts[1]
                    if not path.startswith('/'):
                        path = build_full_path(self.current_path, path)
                    try:
                        content = self.client.read_file(path)
                        self.terminal_output.insert('end', content + "\n\n")
                    except Exception as e:
                        self.terminal_output.insert('end', "Error: " + str(e) + "\n", 'error')
                        self.terminal_output.insert('end', "Recommendation: Ensure file exists and is not a directory.\n\n", 'warning')
            
            elif cmd == 'put':
                if len(parts) < 3:
                    self.terminal_output.insert('end', "Usage: put <local_file> <hdfs_path>\n", 'error')
                    self.terminal_output.insert('end', "Example: put C:\\temp\\file.txt /file.txt\n\n", 'warning')
                else:
                    local_path = parts[1]
                    hdfs_path = parts[2]
                    if not hdfs_path.startswith('/'):
                        hdfs_path = build_full_path(self.current_path, hdfs_path)
                    if not os.path.exists(local_path):
                        self.terminal_output.insert('end', "Local file not found: " + local_path + "\n", 'error')
                        self.terminal_output.insert('end', "Recommendation: Use full path like C:\\folder\\file.txt\n\n", 'warning')
                    else:
                        try:
                            self.terminal_output.insert('end', "Uploading " + local_path + "...\n")
                            self.client.upload_file(local_path, hdfs_path)
                            self.terminal_output.insert('end', "Uploaded to " + hdfs_path + "\n\n", 'success')
                            self.refresh()
                        except Exception as e:
                            self.terminal_output.insert('end', "Error: " + str(e) + "\n", 'error')
                            self.terminal_output.insert('end', "Recommendation: Check HDFS path and ensure datanode is running.\n\n", 'warning')
            
            elif cmd == 'get':
                if len(parts) < 2:
                    self.terminal_output.insert('end', "Usage: get <hdfs_path> [local_file]\n", 'error')
                    self.terminal_output.insert('end', "Example: get /file.txt  or  get /file.txt C:\\output.txt\n\n", 'warning')
                else:
                    hdfs_path = parts[1]
                    if not hdfs_path.startswith('/'):
                        hdfs_path = build_full_path(self.current_path, hdfs_path)
                    local_path = parts[2] if len(parts) > 2 else os.path.basename(hdfs_path)
                    try:
                        self.terminal_output.insert('end', "Downloading to " + local_path + "...\n")
                        self.client.download_file(hdfs_path, local_path)
                        self.terminal_output.insert('end', "Downloaded: " + local_path + "\n\n", 'success')
                    except Exception as e:
                        self.terminal_output.insert('end', "Error: " + str(e) + "\n", 'error')
                        self.terminal_output.insert('end', "Recommendation: Check if file exists with 'ls' command.\n\n", 'warning')
            
            elif cmd == 'mv':
                if len(parts) < 3:
                    self.terminal_output.insert('end', "Usage: mv <src> <dst>\n\n", 'error')
                else:
                    src = parts[1]
                    dst = parts[2]
                    if not src.startswith('/'):
                        src = build_full_path(self.current_path, src)
                    if not dst.startswith('/'):
                        dst = build_full_path(self.current_path, dst)
                    success = self.client.rename(src, dst)
                    if success:
                        self.terminal_output.insert('end', "Moved: " + src + " -> " + dst + "\n\n", 'success')
                        self.refresh()
                    else:
                        self.terminal_output.insert('end', "Failed to move\n\n", 'error')
            
            elif cmd == 'du':
                if len(parts) < 2:
                    self.terminal_output.insert('end', "Usage: du <path>\n\n", 'error')
                else:
                    path = parts[1]
                    if not path.startswith('/'):
                        path = build_full_path(self.current_path, path)
                    status = self.client.get_file_info(path)
                    size = status.get('length', 0)
                    self.terminal_output.insert('end', format_file_size(size) + "\t" + path + "\n\n")
            
            elif cmd == 'stat':
                if len(parts) < 2:
                    self.terminal_output.insert('end', "Usage: stat <path>\n\n", 'error')
                else:
                    path = parts[1]
                    if not path.startswith('/'):
                        path = build_full_path(self.current_path, path)
                    status = self.client.get_file_info(path)
                    self.terminal_output.insert('end', "File: " + path + "\n")
                    self.terminal_output.insert('end', "Type: " + status.get('type', '-') + "\n")
                    self.terminal_output.insert('end', "Size: " + format_file_size(status.get('length', 0)) + "\n")
                    self.terminal_output.insert('end', "Replication: " + str(status.get('replication', '-')) + "\n")
                    self.terminal_output.insert('end', "Block Size: " + format_file_size(status.get('blockSize', 0)) + "\n")
                    self.terminal_output.insert('end', "Owner: " + status.get('owner', '-') + "\n")
                    self.terminal_output.insert('end', "Group: " + status.get('group', '-') + "\n")
                    self.terminal_output.insert('end', "Permission: " + status.get('permission', '-') + "\n\n")
            
            elif cmd == 'clear':
                self.terminal_output.delete(1.0, 'end')
                self.terminal_output.insert('end', "HDFS Terminal - " + self.client.host + ":" + str(self.client.port) + "\n\n")
            
            elif cmd == 'refresh':
                self.refresh()
                self.terminal_output.insert('end', "GUI refreshed\n\n", 'success')
            
            elif cmd == 'exit':
                self.terminal_window.destroy()
            
            else:
                self.terminal_output.insert('end', "Unknown command: " + cmd + "\n", 'error')
                self.terminal_output.insert('end', "Recommendation: Type 'help' to see all available commands.\n", 'warning')
                self.terminal_output.insert('end', "Common commands: ls, cd, mkdir, rm, cat, put, get\n\n", 'warning')
        
        except Exception as e:
            error_msg = str(e)
            self.terminal_output.insert('end', "Error: " + error_msg + "\n", 'error')
            
            if "404" in error_msg or "Not Found" in error_msg:
                self.terminal_output.insert('end', "\nRecommendation: Path does not exist. Use 'ls' to see available paths.\n\n", 'warning')
            elif "Connection" in error_msg or "refused" in error_msg:
                self.terminal_output.insert('end', "\nRecommendation: HDFS is not running. Start containers with:\n", 'warning')
                self.terminal_output.insert('end', "  cd docker && docker-compose up -d namenode datanode\n\n", 'warning')
            elif "Permission" in error_msg or "denied" in error_msg:
                self.terminal_output.insert('end', "\nRecommendation: Check file permissions or use correct user.\n\n", 'warning')
            elif "No such file" in error_msg or "does not exist" in error_msg:
                self.terminal_output.insert('end', "\nRecommendation: File not found. Check the path and try again.\n\n", 'warning')
            elif "already exists" in error_msg:
                self.terminal_output.insert('end', "\nRecommendation: Path already exists. Choose a different name.\n\n", 'warning')
            elif "is a directory" in error_msg:
                self.terminal_output.insert('end', "\nRecommendation: Use 'rm -r' to delete directories.\n\n", 'warning')
            elif "not empty" in error_msg:
                self.terminal_output.insert('end', "\nRecommendation: Directory is not empty. Use 'rm -r' to delete recursively.\n\n", 'warning')
            else:
                self.terminal_output.insert('end', "\nRecommendation: Check command syntax with 'help'\n\n", 'warning')
        
        self.terminal_output.see('end')
        self.terminal_output.tag_config('warning', foreground='#ffa726')
    
    def _terminal_history_up(self):
        if not self.terminal_history:
            return
        
        if self.terminal_history_index > 0:
            self.terminal_history_index -= 1
            self.terminal_input.delete(0, 'end')
            self.terminal_input.insert(0, self.terminal_history[self.terminal_history_index])
        return 'break'
    
    def _terminal_history_down(self):
        if not self.terminal_history:
            return
        
        if self.terminal_history_index < len(self.terminal_history) - 1:
            self.terminal_history_index += 1
            self.terminal_input.delete(0, 'end')
            self.terminal_input.insert(0, self.terminal_history[self.terminal_history_index])
        elif self.terminal_history_index == len(self.terminal_history) - 1:
            self.terminal_history_index = len(self.terminal_history)
            self.terminal_input.delete(0, 'end')
        return 'break'
    
    def run(self):
        self.root.mainloop()
