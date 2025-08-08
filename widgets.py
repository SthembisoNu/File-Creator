import tkinter as tk
from tkinter import ttk

class SearchableComboBox(tk.Frame):
    """
    A custom widget: Entry + dropdown list, with search-as-you-type and create-on-Button.
    - values_func: function returning the list of candidates (optionally filtered by text)
    - on_select: callback(value) when an existing value is selected
    - on_create: callback(value) when a new value is created (via Create button)
    """
    def __init__(self, master, values_func, on_select=None, on_create=None, **entry_kwargs):
        super().__init__(master)
        self.values_func = values_func
        self.on_select = on_select
        self.on_create = on_create

        # Row frame for Entry and Button
        self.row_frame = tk.Frame(self)
        self.row_frame.pack(fill="x", expand=True)

        self.var = tk.StringVar()
        self.entry = ttk.Entry(self.row_frame, textvariable=self.var, **entry_kwargs)
        self.entry.pack(fill="x", expand=True, side="left")
        self.listbox = None

        self.create_btn = ttk.Button(self.row_frame, text="Create", command=self._on_create, state="disabled")
        self.create_btn.pack(side="right", padx=(5, 0))

        self.entry.bind("<KeyRelease>", self._on_keyrelease)
        self.entry.bind("<Return>", self._on_return)
        self.entry.bind("<Down>", self._on_down)
        self.entry.bind("<FocusOut>", self._on_focus_out)

    def _on_keyrelease(self, event=None):
        text = self.var.get()
        values = self.values_func(text)
        if values:
            self._show_listbox(values)
        else:
            self._hide_listbox()
        self._update_create_button()

    def _on_return(self, event=None):
        value = self.var.get().strip()
        values = self.values_func("")
        if value in values:
            if self.on_select:
                self.on_select(value)
        self._hide_listbox()

    def _on_create(self):
        value = self.var.get().strip()
        values = self.values_func("")
        if value and value not in values:
            if self.on_create:
                self.on_create(value)
            self._hide_listbox()
            self._update_create_button()

    def _on_down(self, event=None):
        if self.listbox:
            self.listbox.focus_set()
            self.listbox.selection_set(0)
            return "break"

    def _on_listbox_select(self, event=None):
        if self.listbox:
            selection = self.listbox.curselection()
            if selection:
                value = self.listbox.get(selection[0])
                self.var.set(value)
                if self.on_select:
                    self.on_select(value)
            self._hide_listbox()
            self._update_create_button()

    def _on_listbox_key(self, event):
        if event.keysym == "Return":
            self._on_listbox_select()
            return "break"
        elif event.keysym == "Escape":
            self._hide_listbox()
            self.entry.focus_set()
            return "break"

    def _on_focus_out(self, event=None):
        self.after(100, self._hide_listbox)

    def _show_listbox(self, values):
        self._hide_listbox()
        self.listbox = tk.Listbox(self, height=min(5, len(values)))
        for v in values:
            self.listbox.insert("end", v)
        # Place the listbox below the row_frame (Entry+Button)
        self.listbox.pack(fill="x", padx=0, pady=(2,0))
        self.listbox.bind("<<ListboxSelect>>", self._on_listbox_select)
        self.listbox.bind("<Return>", self._on_listbox_key)
        self.listbox.bind("<Escape>", self._on_listbox_key)
        self.listbox.bind("<FocusOut>", lambda e: self.after(100, self._hide_listbox))

    def _hide_listbox(self):
        if self.listbox:
            self.listbox.destroy()
            self.listbox = None

    def _update_create_button(self):
        value = self.var.get().strip()
        values = self.values_func("")
        if value and value not in values:
            self.create_btn.config(state="normal")
        else:
            self.create_btn.config(state="disabled")

    def set(self, value):
        self.var.set(value)
        self._hide_listbox()
        self._update_create_button()

    def get(self):
        return self.var.get().strip()