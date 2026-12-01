try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, simpledialog
except ImportError:
    import Tkinter as tk
    import ttk
    import tkFileDialog as filedialog
    import tkMessageBox as messagebox

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from client.hdfs_client import HDFSClient
from utils.helpers import format_file_size, format_timestamp, build_full_path
import threading

class FileBrowser:
    def __init__(self, host='localhost', port=9870, user='root'):
        self.client = HDFSClient(host, port, user)
        self.current_path = "/"
        self.root = tk.Tk()
        self.root.title(f"HDFS File Browser - {host}:{port}")
        self.root.geometry("1000x700")
        style = ttk.Style()
        style.theme_use('clam')
        self._create_menu()
        self._create_toolbar()
        self._create_path_bar()
        self._create_file_list()
        self._create_status_bar()
        self._bind_shortcuts()
        self._load_directory(self.current_path)
    
    def _create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Upload File", command=self.upload_file)
        file_menu.add_command(label="Download File", command=self.download_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="New Folder", command=self.create_folder)
        edit_menu.add_command(label="Rename", command=self.rename_item)
        edit_menu.add_command(label="Delete", command=self.delete_item)
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Refresh", command=self.refresh)
    
    def _create_toolbar(self):
        toolbar = tk.Frame(self.root, relief=tk.RAISED, borderwidth=1, bg='#e0e0e0')
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=2, pady=2)
        buttons = [
            ("🏠 Home", self.go_home),
            ("⬆️ Up", self.go_up),
            ("🔄 Refresh", self.refresh),
            ("📁 New", self.create_folder),
            ("⬆️ Upload", self.upload_file),
            ("⬇️ Download", self.download_file),
            ("🗑️ Delete", self.delete_item),
        ]
        for text, command in buttons:
            btn = tk.Button(toolbar, text=text, command=command, relief=tk.FLAT, bg='#e0e0e0', padx=10, pady=5)
            btn.pack(side=tk.LEFT, padx=2)
    
    def _create_path_bar(self):
        path_frame = tk.Frame(self.root, bg='white', relief=tk.SUNKEN, borderwidth=1)
        path_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        tk.Label(path_frame, text="Path:", bg='white', font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
        self.path_var = tk.StringVar(value="/")
        path_entry = tk.Entry(path_frame, textvariable=self.path_var, font=('Arial', 10), bg='white')
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, pady=5)
        path_entry.bind('<Return>', lambda e: self._load_directory(self.path_var.get()))
        tk.Button(path_frame, text="Go", command=lambda: self._load_directory(self.path_var.get()),
                 bg='#4CAF50', fg='white', font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
    
    def _create_file_list(self):
        list_frame = tk.Frame(self.root)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        vsb = tk.Scrollbar(list_frame, orient="vertical")
        hsb = tk.Scrollbar(list_frame, orient="horizontal")
        columns = ("Type", "Size", "Owner", "Modified")
        self.tree = ttk.Treeview(list_frame, columns=columns, yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        self.tree.heading("#0", text="Name")
        self.tree.column("#0", width=350)
        col_widths = {"Type": 80, "Size": 120, "Owner": 100, "Modified": 180}
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths[col])
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        self.tree.bind("<Double-1>", self._on_double_click)
    
    def _create_status_bar(self):
        status_frame = tk.Frame(self.root, relief=tk.SUNKEN, borderwidth=1)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(status_frame, textvariable=self.status_var, anchor=tk.W, padx=5).pack(side=tk.LEFT, fill=tk.X, expand=True)
    
    def _bind_shortcuts(self):
        self.root.bind('<F5>', lambda e: self.refresh())
        self.root.bind('<Delete>', lambda e: self.delete_item())
    
    def _load_directory(self, path):
        self.tree.delete(*self.tree.get_children())
        self.current_path = path
        self.path_var.set(path)
        try:
            self.status_var.set(f"Loading {path}...")
            self.root.config(cursor="watch")
            self.root.update()
            files = self.client.list_directory(path)
            for file_info in files:
                name = file_info['pathSuffix']
                file_type = "📁 DIR" if file_info['type'] == 'DIRECTORY' else "📄 FILE"
                size = format_file_size(file_info.get('length', 0)) if file_info['type'] == 'FILE' else '-'
                owner = file_info.get('owner', '-')
                modified = format_timestamp(file_info['modificationTime'])
                self.tree.insert("", tk.END, text=name, values=(file_type, size, owner, modified), tags=(file_info['type'],))
            self.status_var.set(f"Loaded {len(files)} items from {path}")
            self.root.config(cursor="")
        except Exception as error:
            self.root.config(cursor="")
            messagebox.showerror("Error", f"Failed to load directory:\n{str(error)}")
            self.status_var.set("Error loading directory")
    
    def _on_double_click(self, event):
        selection = self.tree.selection()
        if not selection:
            return
        item = self.tree.item(selection[0])
        if 'DIRECTORY' in item['tags']:
            name = item['text']
            new_path = build_full_path(self.current_path, name)
            self._load_directory(new_path)
    
    def go_home(self):
        self._load_directory("/")
    
    def go_up(self):
        if self.current_path == "/":
            return
        parent = "/".join(self.current_path.rstrip('/').split('/')[:-1]) or "/"
        self._load_directory(parent)
    
    def refresh(self):
        self._load_directory(self.current_path)
    
    def create_folder(self):
        folder_name = simpledialog.askstring("Create Folder", "Enter folder name:", parent=self.root)
        if not folder_name:
            return
        try:
            new_path = build_full_path(self.current_path, folder_name)
            success = self.client.create_directory(new_path)
            if success:
                self.refresh()
                self.status_var.set(f"Created: {folder_name}")
            else:
                messagebox.showerror("Error", "Failed to create folder")
        except Exception as error:
            messagebox.showerror("Error", f"Failed to create folder:\n{str(error)}")
    
    def upload_file(self):
        local_file = filedialog.askopenfilename(parent=self.root)
        if not local_file:
            return
        filename = os.path.basename(local_file)
        hdfs_path = build_full_path(self.current_path, filename)
        def upload_worker():
            try:
                self.status_var.set(f"Uploading {filename}...")
                self.root.config(cursor="watch")
                self.client.upload_file(local_file, hdfs_path)
                self.root.after(0, lambda: self.refresh())
                self.root.after(0, lambda: self.status_var.set(f"Uploaded: {filename}"))
                self.root.after(0, lambda: self.root.config(cursor=""))
            except Exception as error:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Upload failed:\n{str(error)}"))
                self.root.after(0, lambda: self.root.config(cursor=""))
        threading.Thread(target=upload_worker, daemon=True).start()
    
    def download_file(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Select a file to download")
            return
        item = self.tree.item(selection[0])
        if 'DIRECTORY' in item['tags']:
            messagebox.showwarning("Warning", "Cannot download directory")
            return
        filename = item['text']
        local_file = filedialog.asksaveasfilename(initialfile=filename)
        if not local_file:
            return
        hdfs_path = build_full_path(self.current_path, filename)
        def download_worker():
            try:
                self.status_var.set(f"Downloading {filename}...")
                self.root.config(cursor="watch")
                self.client.download_file(hdfs_path, local_file)
                self.root.after(0, lambda: self.status_var.set(f"Downloaded: {filename}"))
                self.root.after(0, lambda: self.root.config(cursor=""))
            except Exception as error:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Download failed:\n{str(error)}"))
                self.root.after(0, lambda: self.root.config(cursor=""))
        threading.Thread(target=download_worker, daemon=True).start()
    
    def delete_item(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Select an item to delete")
            return
        item = self.tree.item(selection[0])
        name = item['text']
        item_type = "folder" if 'DIRECTORY' in item['tags'] else "file"
        if not messagebox.askyesno("Confirm Delete", f"Delete {item_type} '{name}'?"):
            return
        try:
            is_dir = 'DIRECTORY' in item['tags']
            hdfs_path = build_full_path(self.current_path, name)
            success = self.client.delete(hdfs_path, recursive=is_dir)
            if success:
                self.refresh()
                self.status_var.set(f"Deleted: {name}")
            else:
                messagebox.showerror("Error", "Failed to delete item")
        except Exception as error:
            messagebox.showerror("Error", f"Failed to delete:\n{str(error)}")
    
    def rename_item(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Select an item to rename")
            return
        item = self.tree.item(selection[0])
        old_name = item['text']
        new_name = simpledialog.askstring("Rename", f"Rename '{old_name}' to:", initialvalue=old_name, parent=self.root)
        if not new_name or new_name == old_name:
            return
        try:
            src = build_full_path(self.current_path, old_name)
            dst = build_full_path(self.current_path, new_name)
            success = self.client.rename(src, dst)
            if success:
                self.refresh()
                self.status_var.set(f"Renamed: {old_name} → {new_name}")
            else:
                messagebox.showerror("Error", "Failed to rename item")
        except Exception as error:
            messagebox.showerror("Error", f"Failed to rename:\n{str(error)}")
    
    def run(self):
        self.root.mainloop()
