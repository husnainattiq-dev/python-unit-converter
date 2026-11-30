import json
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation, getcontext
from datetime import datetime
from pathlib import Path

# ============================================================
# UNIT CONVERTER | Desktop Application
# Accurate base-unit conversions, special temperature logic,
# and JSON conversion history. Standard-library only.
# ============================================================

getcontext().prec = 28
DATA_FILE = Path(__file__).resolve().with_name("unit_converter_history.json")

# Red premium palette

BG = "#F5F1F1"
CARD = "#FFFFFF"
TEXT = "#2B1718"
MUTED = "#806D6E"
RED = "#B42332"
RED_DARK = "#781B27"
RED_LIGHT = "#FCE8EA"
RED_PALE = "#FFF5F5"
BORDER = "#E8C9CC"
INPUT = "#FFF9F9"
WHITE = "#FFFFFF"
GREEN = "#19734A"

# Each ordinary unit factor represents how many base units are in one unit.
# Length base: meter | Mass base: kilogram | Area base: square meter
# Volume base: liter | Speed base: meter/second | Time base: second
# Digital base: byte | Pressure base: pascal

UNIT_DATA = {
    "Length": {
        "Meter (m)": "1",
        "Kilometer (km)": "1000",
        "Centimeter (cm)": "0.01",
        "Millimeter (mm)": "0.001",
        "Micrometer (µm)": "0.000001",
        "Inch (in)": "0.0254",
        "Foot (ft)": "0.3048",
        "Yard (yd)": "0.9144",
        "Mile (mi)": "1609.344",
        "Nautical mile (nmi)": "1852",
    },
    "Mass": {
        "Kilogram (kg)": "1",
        "Gram (g)": "0.001",
        "Milligram (mg)": "0.000001",
        "Metric tonne (t)": "1000",
        "Pound (lb)": "0.45359237",
        "Ounce (oz)": "0.028349523125",
        "Stone (st)": "6.35029318",
    },
    "Temperature": {
        "Celsius (°C)": "C",
        "Fahrenheit (°F)": "F",
        "Kelvin (K)": "K",
    },
    "Area": {
        "Square meter (m²)": "1",
        "Square kilometer (km²)": "1000000",
        "Square centimeter (cm²)": "0.0001",
        "Square foot (ft²)": "0.09290304",
        "Square yard (yd²)": "0.83612736",
        "Acre (ac)": "4046.8564224",
        "Hectare (ha)": "10000",
    },
    "Volume": {
        "Liter (L)": "1",
        "Milliliter (mL)": "0.001",
        "Cubic meter (m³)": "1000",
        "Cubic centimeter (cm³)": "0.001",
        "US gallon (US gal)": "3.785411784",
        "Imperial gallon (Imp gal)": "4.54609",
        "US fluid ounce (US fl oz)": "0.0295735295625",
        "US cup": "0.2365882365",
    },
    "Speed": {
        "Meter/second (m/s)": "1",
        "Kilometer/hour (km/h)": "0.2777777777777777777777777778",
        "Mile/hour (mph)": "0.44704",
        "Foot/second (ft/s)": "0.3048",
        "Knot (kn)": "0.5144444444444444444444444444",
    },
    "Time": {
        "Second (s)": "1",
        "Millisecond (ms)": "0.001",
        "Minute (min)": "60",
        "Hour (h)": "3600",
        "Day (d)": "86400",
        "Week (wk)": "604800",
    },
    "Digital Storage": {
        "Bit (bit)": "0.125",
        "Byte (B)": "1",
        "Kilobyte (kB)": "1000",
        "Megabyte (MB)": "1000000",
        "Gigabyte (GB)": "1000000000",
        "Terabyte (TB)": "1000000000000",
        "Kibibyte (KiB)": "1024",
        "Mebibyte (MiB)": "1048576",
        "Gibibyte (GiB)": "1073741824",
        "Tebibyte (TiB)": "1099511627776",
    },
    "Pressure": {
        "Pascal (Pa)": "1",
        "Kilopascal (kPa)": "1000",
        "Bar": "100000",
        "Standard atmosphere (atm)": "101325",
        "PSI (lbf/in²)": "6894.757293168",
        "Millimeter of mercury (mmHg)": "133.322387415",
    },
}
DEFAULT_UNITS = {
    "Length": ("Meter (m)", "Kilometer (km)"),
    "Mass": ("Kilogram (kg)", "Pound (lb)"),
    "Temperature": ("Celsius (°C)", "Fahrenheit (°F)"),
    "Area": ("Square meter (m²)", "Square foot (ft²)"),
    "Volume": ("Liter (L)", "US gallon (US gal)"),
    "Speed": ("Kilometer/hour (km/h)", "Mile/hour (mph)"),
    "Time": ("Hour (h)", "Minute (min)"),
    "Digital Storage": ("Megabyte (MB)", "Kibibyte (KiB)"),
    "Pressure": ("Kilopascal (kPa)", "PSI (lbf/in²)"),
}
def to_decimal(value):
    """Parse user input without introducing binary floating-point error."""
    try:
        number = Decimal(value.strip().replace(",", ""))
    except (InvalidOperation, AttributeError):
        raise ValueError("Enter a valid number, for example 125 or 12.5.")
    if not number.is_finite():
        raise ValueError("Enter a finite number.")
    return number
def convert_value(value, category, from_unit, to_unit):
    """Convert using a shared base unit; temperature uses Kelvin as base."""
    if category == "Temperature":
        if from_unit == "Celsius (°C)":
            base = value + Decimal("273.15")
        elif from_unit == "Fahrenheit (°F)":
            base = (value + Decimal("459.67")) * Decimal(5) / Decimal(9)
        else:
            base = value
        if base < 0:
            raise ValueError("Temperature cannot be below absolute zero.")
        if to_unit == "Celsius (°C)":
            return base - Decimal("273.15")
        if to_unit == "Fahrenheit (°F)":
            return base * Decimal(9) / Decimal(5) - Decimal("459.67")
        return base
    factors = UNIT_DATA[category]
    base_value = value * Decimal(factors[from_unit])
    return base_value / Decimal(factors[to_unit])
def format_number(value):
    """Readable decimal output without unnecessary trailing zeroes."""
    if value == 0:
        return "0"
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text
class UnitConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Unit Converter | Precision Studio")
        self.root.configure(bg=BG)
        self.root.minsize(1000, 700)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.geometry(
                f"{self.root.winfo_screenwidth()}x"
                f"{self.root.winfo_screenheight()}+0+0"
            )
        self.category_var = tk.StringVar(value="Length")
        self.from_var = tk.StringVar()
        self.to_var = tk.StringVar()
        self.amount_var = tk.StringVar(value="1")
        self.result_var = tk.StringVar(value="1")
        self.status_var = tk.StringVar(value="Ready to convert")
        self.history = []
        self.setup_style()
        self.build_ui()
        self.load_history()
        self.update_units()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Converter.TCombobox",
            fieldbackground=INPUT,
            background=RED_LIGHT,
            foreground=TEXT,
            arrowcolor=RED_DARK,
            padding=9,
            font=("Segoe UI", 10),
        )
        style.map(
            "Converter.TCombobox",
            fieldbackground=[("readonly", INPUT)],
            selectbackground=[("readonly", INPUT)],
            selectforeground=[("readonly", TEXT)],
        )
        style.configure(
            "History.Treeview",
            background=WHITE,
            fieldbackground=WHITE,
            foreground=TEXT,
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        style.configure(
            "History.Treeview.Heading",
            background=RED_LIGHT,
            foreground=RED_DARK,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padding=9,
        )
        style.map(
            "History.Treeview",
            background=[("selected", "#F6C9CE")],
            foreground=[("selected", TEXT)],
        )
    def make_label(self, parent, text, color=MUTED, size=10, bold=False):
        return tk.Label(
            parent,
            text=text,
            bg=parent.cget("bg"),
            fg=color,
            font=("Segoe UI", size, "bold" if bold else "normal"),
        )
    def make_button(self, parent, text, command, primary=False, danger=False):
        background = RED if primary else RED_LIGHT if not danger else "#F8DADD"
        foreground = WHITE if primary else RED_DARK
        active = RED_DARK if primary else "#F2C4C9"
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=background,
            fg=foreground,
            activebackground=active,
            activeforeground=WHITE if primary else RED_DARK,
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=15,
            pady=10,
            font=("Segoe UI", 9, "bold"),
        )
    def make_card(self, parent, padding=18):
        frame = tk.Frame(
            parent,
            bg=CARD,
            padx=padding,
            pady=padding,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        return frame
    def build_ui(self):
        outer = tk.Frame(self.root, bg=BG)
        outer.pack(fill="both", expand=True, padx=24, pady=18)

        # Header

        header = tk.Frame(outer, bg=RED_DARK, padx=22, pady=12)
        header.pack(fill="x", pady=(0, 14))
        tk.Label(
            header,
            text="SMART MEASUREMENT TOOL",
            bg=RED_DARK,
            fg="#FFC8CD",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Unit Converter",
            bg=RED_DARK,
            fg=WHITE,
            font=("Segoe UI", 27, "bold"),
        ).pack(anchor="w", pady=(2, 0))
        tk.Label(
            header,
            text="Convert everyday measurements with clarity and precision.",
            bg=RED_DARK,
            fg="#F8DDE0",
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(3, 0))

        # Converter panel

        converter = self.make_card(outer, 14)
        converter.pack(fill="x", pady=(0, 13))
        self.make_label(
            converter, "CONVERSION SETTINGS", RED_DARK, 11, True
        ).pack(anchor="w", pady=(0, 8))
        category_row = tk.Frame(converter, bg=CARD)
        category_row.pack(fill="x", pady=(0, 8))
        self.make_label(
            category_row, "Measurement category", TEXT, 9, True
        ).pack(anchor="w", pady=(0, 6))
        self.category_box = ttk.Combobox(
            category_row,
            textvariable=self.category_var,
            values=list(UNIT_DATA),
            state="readonly",
            style="Converter.TCombobox",
            font=("Segoe UI", 10),
        )
        self.category_box.pack(fill="x", ipady=3)
        self.category_box.bind("<<ComboboxSelected>>", self.on_category_change)
        conversion_row = tk.Frame(converter, bg=CARD)
        conversion_row.pack(fill="x")
        conversion_row.columnconfigure(0, weight=5)
        conversion_row.columnconfigure(1, weight=1)
        conversion_row.columnconfigure(2, weight=5)
        from_panel = tk.Frame(conversion_row, bg=CARD)
        from_panel.grid(row=0, column=0, sticky="ew")
        self.make_label(from_panel, "FROM", MUTED, 9, True).pack(
            anchor="w", pady=(0, 6)
        )
        self.amount_entry = tk.Entry(
            from_panel,
            textvariable=self.amount_var,
            bg=INPUT,
            fg=TEXT,
            insertbackground=RED_DARK,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=RED,
            font=("Segoe UI", 17, "bold"),
            justify="left",
        )
        self.amount_entry.pack(fill="x", ipady=8)
        self.from_box = ttk.Combobox(
            from_panel,
            textvariable=self.from_var,
            state="readonly",
            style="Converter.TCombobox",
        )
        self.from_box.pack(fill="x", pady=(8, 0))
        swap_panel = tk.Frame(conversion_row, bg=CARD)
        swap_panel.grid(row=0, column=1, padx=12, sticky="n")
        tk.Label(
            swap_panel,
            text="⇄",
            bg=CARD,
            fg=RED,
            font=("Segoe UI", 25, "bold"),
        ).pack(pady=(29, 0))
        self.make_button(
            swap_panel, "SWAP", self.swap_units
        ).pack(pady=(5, 0))
        to_panel = tk.Frame(conversion_row, bg=CARD)
        to_panel.grid(row=0, column=2, sticky="ew")
        self.make_label(to_panel, "TO", MUTED, 9, True).pack(
            anchor="w", pady=(0, 6)
        )
        result_box = tk.Frame(
            to_panel,
            bg=RED_PALE,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        result_box.pack(fill="x", ipady=7)
        self.result_label = tk.Label(
            result_box,
            textvariable=self.result_var,
            bg=RED_PALE,
            fg=RED_DARK,
            font=("Segoe UI", 18, "bold"),
            anchor="w",
            padx=12,
        )
        self.result_label.pack(fill="x", pady=2)
        self.to_box = ttk.Combobox(
            to_panel,
            textvariable=self.to_var,
            state="readonly",
            style="Converter.TCombobox",
        )
        self.to_box.pack(fill="x", pady=(8, 0))
        button_row = tk.Frame(converter, bg=CARD)
        button_row.pack(fill="x", pady=(10, 0))
        self.make_button(
            button_row, "Convert", self.convert, primary=True
        ).pack(side="left")
        self.make_button(
            button_row, "Clear", self.clear
        ).pack(side="left", padx=8)
        self.make_button(
            button_row, "Copy Result", self.copy_result
        ).pack(side="left")
        tk.Label(
            converter,
            textvariable=self.status_var,
            bg=CARD,
            fg=GREEN,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(7, 0))
        self.amount_var.trace_add("write", self.live_convert)
        self.from_box.bind("<<ComboboxSelected>>", self.live_convert)
        self.to_box.bind("<<ComboboxSelected>>", self.live_convert)
        self.root.bind("<Return>", lambda _event: self.convert())
        self.root.bind("<Control-l>", lambda _event: self.clear())

        # History panel
        
        history_card = self.make_card(outer, 14)
        history_card.configure(height=300)
        history_card.pack(fill="both", expand=True, pady=(0, 2))
        
        # Keep the history panel tall enough for the heading, several rows,
        # scrollbar and action buttons on maximized desktop screens.

        history_card.pack_propagate(False)
        history_header = tk.Frame(history_card, bg=CARD)
        history_header.pack(fill="x", pady=(0, 9))
        self.make_label(
            history_header, "CONVERSION HISTORY", RED_DARK, 11, True
        ).pack(side="left")
        self.history_count = tk.Label(
            history_header,
            text="0 records",
            bg=CARD,
            fg=RED,
            font=("Segoe UI", 9, "bold"),
        )
        self.history_count.pack(side="right")
        table_frame = tk.Frame(history_card, bg=CARD)
        table_frame.pack(fill="both", expand=True)
        columns = ("date", "category", "conversion", "result")
        self.history_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="History.Treeview",
            selectmode="extended",
            height=6,
        )
        headings = [
            ("date", "DATE & TIME", 150, "center"),
            ("category", "CATEGORY", 130, "w"),
            ("conversion", "CONVERSION", 370, "w"),
            ("result", "RESULT", 220, "w"),
        ]
        for key, title, width, anchor in headings:
            self.history_tree.heading(key, text=title, anchor="center")
            self.history_tree.column(key, width=width, anchor=anchor)
        history_scroll = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.history_tree.yview
        )
        self.history_tree.configure(yscrollcommand=history_scroll.set)
        self.history_tree.pack(side="left", fill="both", expand=True)
        history_scroll.pack(side="right", fill="y")
        tk.Label(
            history_card,
            text="Select a record below to delete it, or clear the full history.",
            bg=CARD,
            fg=MUTED,
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(5, 0))
        history_actions = tk.Frame(history_card, bg=CARD)
        history_actions.pack(fill="x", pady=(10, 0))
        self.make_button(
            history_actions, "Delete Selected", self.delete_history, danger=True
        ).pack(side="left")
        self.make_button(
            history_actions, "Clear History", self.clear_history
        ).pack(side="left", padx=8)
        self.make_label(
            outer,
            "History is saved locally in unit_converter_history.json",
            MUTED,
            8,
        ).pack(anchor="w", pady=(7, 0))
    def update_units(self):
        category = self.category_var.get()
        units = list(UNIT_DATA[category])
        self.from_box["values"] = units
        self.to_box["values"] = units
        default_from, default_to = DEFAULT_UNITS[category]
        self.from_var.set(default_from)
        self.to_var.set(default_to)
        self.live_convert()
    def on_category_change(self, _event=None):
        self.update_units()
    def live_convert(self, *_args):
        if not self.from_var.get() or not self.to_var.get():
            return
        try:
            value = to_decimal(self.amount_var.get())
            result = convert_value(
                value,
                self.category_var.get(),
                self.from_var.get(),
                self.to_var.get(),
            )
            self.result_var.set(format_number(result))
            self.status_var.set("Conversion calculated")
        except ValueError as error:
            self.result_var.set("—")
            self.status_var.set(str(error))
    def convert(self):
        try:
            value = to_decimal(self.amount_var.get())
            category = self.category_var.get()
            from_unit = self.from_var.get()
            to_unit = self.to_var.get()
            result = convert_value(value, category, from_unit, to_unit)
        except (ValueError, KeyError) as error:
            messagebox.showwarning("Cannot convert", str(error))
            return
        result_text = format_number(result)
        self.result_var.set(result_text)
        self.status_var.set("Conversion completed successfully")
        record = {
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "category": category,
            "input_value": format_number(value),
            "from_unit": from_unit,
            "to_unit": to_unit,
            "result": result_text,
        }
        self.history.insert(0, record)
        self.history = self.history[:500]
        if self.save_history():
            self.refresh_history()
    def swap_units(self):
        old_from = self.from_var.get()
        self.from_var.set(self.to_var.get())
        self.to_var.set(old_from)
        self.live_convert()
    def clear(self):
        self.amount_var.set("")
        self.result_var.set("")
        self.status_var.set("Enter a value to start converting")
        self.amount_entry.focus_set()
    def copy_result(self):
        result = self.result_var.get()
        if not result or result == "—":
            messagebox.showinfo("No result", "There is no valid result to copy.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(result)
        self.status_var.set("Result copied to clipboard")
    def load_history(self):
        if DATA_FILE.exists():
            try:
                with DATA_FILE.open("r", encoding="utf-8") as file:
                    data = json.load(file)
                if not isinstance(data, list):
                    raise ValueError("History file must contain a list.")
                self.history = [
                    item for item in data
                    if isinstance(item, dict)
                    and {"created_at", "category", "input_value",
                         "from_unit", "to_unit", "result"} <= item.keys()
                ][:500]
            except (OSError, json.JSONDecodeError, ValueError) as error:
                messagebox.showwarning(
                    "History could not be loaded",
                    f"Saved history could not be read:\n{error}"
                )
                self.history = []
        self.refresh_history()
    def save_history(self):
        temp_file = DATA_FILE.with_suffix(".tmp")
        try:
            with temp_file.open("w", encoding="utf-8") as file:
                json.dump(self.history, file, indent=2, ensure_ascii=False)
            temp_file.replace(DATA_FILE)
            return True
        except OSError as error:
            messagebox.showerror(
                "Save error",
                f"Could not save conversion history:\n{error}"
            )
            return False
    def refresh_history(self):
        self.history_tree.delete(*self.history_tree.get_children())
        for index, item in enumerate(self.history):
            conversion = (
                f'{item["input_value"]} {item["from_unit"]}  →  '
                f'{item["to_unit"]}'
            )
            result = f'{item["result"]} {item["to_unit"]}'
            self.history_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    item["created_at"],
                    item["category"],
                    conversion,
                    result,
                ),
            )
        self.history_count.config(text=f"{len(self.history)} records")
    def delete_history(self):
        selected = sorted(
            (int(item) for item in self.history_tree.selection()),
            reverse=True,
        )
        if not selected:
            messagebox.showinfo(
                "Select records", "Select one or more history records first."
            )
            return
        if not messagebox.askyesno(
            "Confirm deletion",
            f"Delete {len(selected)} selected history record(s)?"
        ):
            return
        previous = self.history.copy()
        for index in selected:
            del self.history[index]
        if self.save_history():
            self.refresh_history()
        else:
            self.history = previous
            self.refresh_history()
    def clear_history(self):
        if not self.history:
            messagebox.showinfo("History empty", "There are no saved records.")
            return
        if not messagebox.askyesno(
            "Clear all history",
            "Are you sure you want to delete all conversion history?"
        ):
            return
        previous = self.history.copy()
        self.history = []
        if self.save_history():
            self.refresh_history()
        else:
            self.history = previous
            self.refresh_history()
    def close(self):
        self.root.destroy()
if __name__ == "__main__":
    root = tk.Tk()
    app = UnitConverter(root)
    root.mainloop()
