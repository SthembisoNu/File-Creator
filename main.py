import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
from widgets import SearchableComboBox

# Read the default directory from config.txt
with open("config.txt", "r", encoding="utf-8") as cfg:
    DEFAULT_DIRECTORY = cfg.read().strip()

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class FolderManagerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Folder Manager App")
        self.geometry("400x370")

        self.main_folder = ""
        self.sub_folder = ""
        self.po_folder = ""

        self.build_ui()

    def build_ui(self):
        # --- Step 1: Client Folder (SearchableComboBox) ---
        tk.Label(self, text="1. Client Folder:").pack(anchor="w", padx=10, pady=(10, 0))

        def get_client_folders(filter_text):
            try:
                return [
                    f for f in os.listdir(DEFAULT_DIRECTORY)
                    if os.path.isdir(os.path.join(DEFAULT_DIRECTORY, f)) and filter_text.lower() in f.lower()
                ]
            except Exception:
                return []

        def on_client_select(value):
            self.main_folder = value

        def on_client_create(value):
            if not value:
                messagebox.showerror("Error", "Client name cannot be empty.")
                return
            full_path = os.path.join(DEFAULT_DIRECTORY, value)
            try:
                os.makedirs(os.path.join(full_path, "New"), exist_ok=True)
                os.makedirs(os.path.join(full_path, "Repairs"), exist_ok=True)
                messagebox.showinfo("Success", f"Created '{value}' with New and Repairs")
                self.main_folder = value
            except Exception as e:
                messagebox.showerror("Error", str(e))

        self.client_search = SearchableComboBox(
            self,
            values_func=get_client_folders,
            on_select=on_client_select,
            on_create=on_client_create
        )
        self.client_search.pack(fill="x", padx=10)

        # --- Step 2: Subfolder ---
        tk.Label(self, text="2. Meter Condition:").pack(anchor="w", padx=10, pady=(15, 0))
        self.sub_dropdown = ttk.Combobox(self, values=["New", "Repairs"], state="readonly")
        self.sub_dropdown.pack(fill="x", padx=10)
        self.sub_dropdown.bind("<<ComboboxSelected>>", self.select_sub_folder)

        # --- Step 3: PO Folder (SearchableComboBox) ---
        tk.Label(self, text="3. PO Folder (Must start with 'PO'):").pack(anchor="w", padx=10, pady=(15, 0))

        def get_po_folders(filter_text):
            path = self.get_sub_folder_path()
            try:
                return [
                    f for f in os.listdir(path)
                    if os.path.isdir(os.path.join(path, f)) and filter_text.lower() in f.lower()
                ] if os.path.isdir(path) else []
            except Exception:
                return []

        def on_po_select(value):
            self.po_folder = value

        def on_po_create(value):
            if not value.startswith("PO"):
                messagebox.showerror("Error", "Folder name must start with 'PO'")
                return
            base_path = self.get_sub_folder_path()
            if not os.path.isdir(base_path):
                messagebox.showerror("Error", "Subfolder path is not valid.")
                return
            full_path = os.path.join(base_path, value)
            try:
                os.makedirs(full_path, exist_ok=True)
                messagebox.showinfo("Success", f"PO Folder '{value}' created.")
                self.po_folder = value
            except Exception as e:
                messagebox.showerror("Error", str(e))

        self.po_search = SearchableComboBox(
            self,
            values_func=get_po_folders,
            on_select=on_po_select,
            on_create=on_po_create
        )
        self.po_search.pack(fill="x", padx=10)

        # --- Step 4: Final Folder ---
        tk.Label(self, text="4. Delivery Note Folder:").pack(anchor="w", padx=10, pady=(15, 0))
        self.final_entry = tk.Entry(self)
        self.final_entry.pack(fill="x", padx=10)

        tk.Button(self, text="Create Delivery Note Folder", command=self.create_final_folder).pack(pady=10)

    def get_folders(self, path, filter_text=""):
        try:
            return [
                f for f in os.listdir(path)
                if os.path.isdir(os.path.join(path, f)) and filter_text.lower() in f.lower()
            ]
        except Exception:
            return []

    def select_sub_folder(self, event=None):
        self.sub_folder = self.sub_dropdown.get()
        # Optionally, clear PO selection when subfolder changes
        if hasattr(self, "po_search"):
            self.po_search.set("")

    def get_sub_folder_path(self):
        return os.path.join(DEFAULT_DIRECTORY, self.main_folder, self.sub_folder)

    def create_final_folder(self):
        final_name = self.final_entry.get().strip()
        if not final_name:
            messagebox.showerror("Error", "Delivery Note cannot be empty.")
            return

        path = os.path.join(self.get_sub_folder_path(), self.po_folder)
        if not os.path.isdir(path):
            messagebox.showerror("Error", "PO Folder path is invalid.")
            return

        final_path = os.path.join(path, final_name)
        try:
            os.makedirs(final_path, exist_ok=True)
            messagebox.showinfo("Success", f"Delivery Note '{final_name}' created inside PO folder.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    app = FolderManagerApp()
    try:
        app.iconbitmap(resource_path("assets/folder.ico"))
    except Exception:
        pass  # Ignore if icon not found
    app.mainloop()