from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

from .errors import NCalcError
from .lexer import Lexer
from .parser import Parser
from .pipeline import collect_input_names, compile_source, format_ast, format_ir, format_outputs, format_tokens


class NCalcStudio:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("NostalgicCalc Studio")
        self.root.geometry("1200x760")
        self.root.minsize(980, 640)
        self.sample_items = self._samples()
        self.index = 0
        self.palette = {
            "bg": "#17111b",
            "panel": "#22192a",
            "panel_alt": "#2a1d33",
            "editor": "#120d17",
            "text": "#fff7fb",
            "muted": "#e2c8f2",
            "pink": "#ff4fa3",
            "orange": "#ff9f43",
            "yellow": "#ffd166",
            "green": "#2ee59d",
            "cyan": "#36d6ff",
            "blue": "#6aa8ff",
            "violet": "#b07dff",
            "red": "#ff5d73",
        }
        self._style()
        self._layout()

    def _style(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        self.root.configure(bg=self.palette["bg"])
        self.root.option_add("*Font", ("Segoe UI", 10))
        style.configure("TFrame", background=self.palette["bg"])
        style.configure("Hero.TFrame", background=self.palette["bg"])
        style.configure("Panel.TFrame", background=self.palette["panel"])
        style.configure("PanelAlt.TFrame", background=self.palette["panel_alt"])
        style.configure("Head.TLabel", background=self.palette["bg"], foreground=self.palette["text"], font=("Segoe UI", 20, "bold"))
        style.configure("Sub.TLabel", background=self.palette["bg"], foreground=self.palette["muted"], font=("Segoe UI", 10))
        style.configure("Badge.TLabel", background=self.palette["panel_alt"], foreground=self.palette["text"], font=("Segoe UI", 9, "bold"), padding=(10, 4))
        style.configure("Status.TLabel", background=self.palette["bg"], foreground=self.palette["text"], font=("Segoe UI", 9))
        style.configure("TLabel", background=self.palette["bg"], foreground=self.palette["text"])
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("TCombobox", padding=5)
        style.configure("TNotebook", background=self.palette["panel"], borderwidth=0)
        style.configure("TNotebook.Tab", padding=(12, 8), font=("Segoe UI", 10, "bold"))
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.palette["violet"]), ("active", self.palette["cyan"])],
            foreground=[("selected", self.palette["text"]), ("active", self.palette["text"])],
        )
        style.configure("TLabelframe", background=self.palette["panel"], foreground=self.palette["text"])
        style.configure("TLabelframe.Label", background=self.palette["panel"], foreground=self.palette["text"], font=("Segoe UI", 10, "bold"))
        style.configure("Accent.TCombobox", fieldbackground=self.palette["editor"], background=self.palette["editor"], foreground=self.palette["text"])

    def _layout(self) -> None:
        shell = ttk.Frame(self.root, padding=14)
        shell.pack(fill="both", expand=True)

        top = ttk.Frame(shell, style="Hero.TFrame")
        top.pack(fill="x", pady=(0, 12))
        ttk.Label(top, text="NostalgicCalc Studio", style="Head.TLabel").pack(anchor="w")
        ttk.Label(
            top,
            text="A retro calculator compiler workspace for demos, debugging, and phase-by-phase explanation.",
            style="Sub.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        rainbow = ttk.Frame(shell, style="PanelAlt.TFrame", padding=(4, 4))
        rainbow.pack(fill="x", pady=(0, 12))
        for color in ["pink", "orange", "yellow", "green", "cyan", "blue", "violet"]:
            strip = tk.Frame(rainbow, bg=self.palette[color], height=7)
            strip.pack(side="left", fill="x", expand=True, padx=2)

        banner = ttk.Frame(shell, style="Panel.TFrame", padding=(14, 10))
        banner.pack(fill="x", pady=(0, 14))
        ttk.Label(banner, text="NostalgicCalc", style="Badge.TLabel").pack(side="left")
        ttk.Label(banner, text="INPUT, assignment, PRINT, sqrt, %, and power expressions", style="Sub.TLabel").pack(side="left", padx=(12, 0))

        body = ttk.Frame(shell)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        left = ttk.Frame(body, style="Panel.TFrame", padding=12)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.rowconfigure(3, weight=1)
        left.columnconfigure(0, weight=1)

        input_box = ttk.LabelFrame(left, text="INPUT values")
        input_box.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        input_box.columnconfigure(0, weight=1)
        ttk.Label(
            input_box,
            text="Enter one value per INPUT statement. You can separate values with commas or new lines.",
            style="Sub.TLabel",
            wraplength=540,
            justify="left",
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(8, 6))
        self.inputs_entry = tk.Text(
            input_box,
            height=4,
            wrap="word",
            background=self.palette["editor"],
            foreground=self.palette["text"],
            insertbackground=self.palette["text"],
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground=self.palette["violet"],
            highlightcolor=self.palette["cyan"],
            padx=10,
            pady=8,
        )
        self.inputs_entry.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.inputs_entry.insert("1.0", "20\n25")

        controls = ttk.Frame(left, style="Panel.TFrame")
        controls.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        controls.columnconfigure(1, weight=1)
        self._colored_button(controls, "Run Debug", self.palette["green"], self.run_debug).grid(row=0, column=0, sticky="w")
        self._colored_button(controls, "Open File", self.palette["cyan"], self.open_file).grid(row=0, column=2, sticky="w", padx=(8, 0))
        self._colored_button(controls, "Clear", self.palette["red"], self.clear_workspace).grid(row=0, column=3, sticky="w", padx=(8, 0))

        sample_bar = ttk.Frame(left, style="Panel.TFrame")
        sample_bar.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        sample_bar.columnconfigure(1, weight=1)
        ttk.Label(sample_bar, text="Demo sample:", style="Sub.TLabel").grid(row=0, column=0, sticky="w")
        self.sample_choice = tk.StringVar(value=self.sample_items[self.index][0])
        self.sample_picker = ttk.Combobox(
            sample_bar,
            textvariable=self.sample_choice,
            values=[name for name, _ in self.sample_items],
            state="readonly",
            style="Accent.TCombobox",
        )
        self.sample_picker.grid(row=0, column=1, sticky="ew", padx=(8, 8))
        self._colored_button(sample_bar, "Load Selected", self.palette["orange"], self.load_selected_sample).grid(row=0, column=2, sticky="e")
        self._colored_button(sample_bar, "Next Sample", self.palette["violet"], self.load_sample).grid(row=0, column=3, sticky="e", padx=(8, 0))

        source_box = ttk.LabelFrame(left, text="Source")
        source_box.grid(row=3, column=0, sticky="nsew")
        source_box.rowconfigure(0, weight=1)
        source_box.columnconfigure(0, weight=1)
        self.source = scrolledtext.ScrolledText(
            source_box,
            wrap="none",
            font=("Consolas", 11),
            background="#100C0D",
            foreground="#F6F0EE",
            insertbackground="#F6F0EE",
            relief="flat",
            padx=8,
            pady=8,
        )
        self.source.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self.source.insert("1.0", self.sample_items[self.index][1])
        self.inputs_entry.focus_set()

        right = ttk.Frame(body, style="PanelAlt.TFrame", padding=12)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)

        self.tabs = ttk.Notebook(right)
        self.tabs.grid(row=0, column=0, sticky="nsew")
        self.tokens_view = self._tab("Tokens")
        self.ast_view = self._tab("AST")
        self.ir_view = self._tab("IR")
        self.optimized_view = self._tab("Optimized IR")
        self.output_view = self._tab("Output")
        self.status_view = self._tab("Status")

        status = ttk.Frame(shell)
        status.pack(fill="x", pady=(12, 0))
        self.status_label = ttk.Label(status, text="Ready.", style="Status.TLabel")
        self.status_label.pack(anchor="w")

    def _tab(self, title: str) -> scrolledtext.ScrolledText:
        frame = ttk.Frame(self.tabs)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        widget = scrolledtext.ScrolledText(frame, wrap="none", font=("Consolas", 10), background="#100C0D", foreground="#F6F0EE", insertbackground="#F6F0EE", relief="flat")
        widget.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        widget.configure(state="disabled")
        self.tabs.add(frame, text=title)
        return widget

    def _colored_button(self, parent: tk.Widget, text: str, color: str, command) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="#121212",
            activebackground="#ffffff",
            activeforeground="#121212",
            relief="flat",
            bd=0,
            padx=14,
            pady=8,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
        )

    def _set(self, widget: scrolledtext.ScrolledText, text: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    def _samples(self) -> list[str]:
        return [
            ("Add Two Inputs", "INPUT A\nINPUT B\nSUM = A + B\nPRINT SUM\n"),
            ("Percentage Demo", "INPUT X\nRATE = 10%\nOUT = X * (1 + RATE)\nPRINT OUT\n"),
            ("Sqrt and Power", "INPUT N\nROOT = sqrt(N)\nRESULT = (ROOT + 2) ^ 3\nPRINT RESULT\n"),
            ("Divide and Shift", "INPUT P\nQ = P / 2\nR = Q + 5\nPRINT R\n"),
            ("Bracket Flow", "INPUT A\nB = (A + 3) * 4\nC = B - 6\nPRINT C\n"),
            ("Square Demo", "INPUT M\nN = M ^ 2\nPRINT N\n"),
        ]

    def load_sample(self) -> None:
        self.index = (self.index + 1) % len(self.sample_items)
        self._apply_sample(self.index)

    def load_selected_sample(self) -> None:
        selected = self.sample_choice.get()
        for idx, (name, source) in enumerate(self.sample_items):
            if name == selected:
                self.index = idx
                self._apply_sample(idx)
                return
        self._set_status(f"Sample not found: {selected}")

    def _apply_sample(self, idx: int) -> None:
        title, source = self.sample_items[idx]
        self.source.delete("1.0", "end")
        self.source.insert("1.0", source)
        self.sample_choice.set(title)
        self.inputs_entry.focus_set()
        self._set(self.status_view, f"Loaded sample {idx + 1} of {len(self.sample_items)}: {title}")
        self._set_status(f"Loaded {title}.")

    def clear_workspace(self) -> None:
        self.source.delete("1.0", "end")
        self.inputs_entry.delete("1.0", "end")
        self.sample_choice.set(self.sample_items[self.index][0])
        for widget in [self.tokens_view, self.ast_view, self.ir_view, self.optimized_view, self.output_view, self.status_view]:
            self._set(widget, "")
        self._set_status("Workspace cleared.")

    def _set_status(self, text: str) -> None:
        self.status_label.configure(text=text)

    def open_file(self) -> None:
        path = filedialog.askopenfilename(title="Open NostalgicCalc Source", filetypes=[("NostalgicCalc", "*.nc"), ("All files", "*.*")])
        if not path:
            return
        self.source.delete("1.0", "end")
        self.source.insert("1.0", Path(path).read_text(encoding="utf-8"))
        self.inputs_entry.focus_set()
        self._set_status(f"Loaded file: {Path(path).name}")

    def run_debug(self) -> None:
        src = self.source.get("1.0", "end").strip()
        if not src:
            messagebox.showinfo("NostalgicCalc", "Enter source code first.")
            return
        try:
            inputs = self._read_inputs(src)
            result = compile_source(src + "\n", inputs=inputs)
            self._set(self.tokens_view, format_tokens(result.tokens))
            self._set(self.ast_view, format_ast(result.ast))
            self._set(self.ir_view, format_ir(result.ir))
            self._set(self.optimized_view, format_ir(result.optimized_ir))
            self._set(self.output_view, format_outputs(result.outputs))
            self._set(self.status_view, "Compilation successful.")
            self._set_status("Compilation successful.")
        except NCalcError as exc:
            self._set(self.status_view, str(exc))
            self._set_status(str(exc))
            messagebox.showerror("NostalgicCalc error", str(exc))

    def _read_inputs(self, src: str) -> list[float]:
        names = collect_input_names(Parser(Lexer().scan(src)).parse())
        raw = self.inputs_entry.get("1.0", "end").strip()
        if not names:
            return []
        if not raw:
            raise NCalcError(f"This program expects {len(names)} input value(s). Enter them in the input bar.")
        values = [item.strip() for item in raw.replace("\n", ",").split(",") if item.strip()]
        if len(values) < len(names):
            raise NCalcError(f"Expected {len(names)} input value(s), got {len(values)}.")
        return [float(value) for value in values[: len(names)]]

    def run(self) -> None:
        self.root.mainloop()


def launch_gui() -> None:
    NCalcStudio().run()
