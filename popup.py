"""Show the publisher catalogue in a small, searchable desktop window."""

import csv
import tkinter as tk
from collections import Counter
from pathlib import Path
from tkinter import ttk


# Read the catalogue stored next to this Python file.
catalogue_path = Path(__file__).with_name("Catalogue.csv")
with catalogue_path.open(encoding="utf-8-sig", newline="") as file:
    outlets = list(csv.DictReader(file))

counts = Counter(row["source_type"] for row in outlets)


# Set up the main window.
window = tk.Tk()
window.title("Publisher Type Classifier | Catalogue")
window.geometry("900x650")
window.minsize(720, 520)
window.configure(bg="#F3F6FA")

# Use a consistent style for the table and scrollbar.
style = ttk.Style(window)
style.theme_use("clam")
style.configure(
    "Catalogue.Treeview",
    background="#FFFFFF",
    fieldbackground="#FFFFFF",
    foreground="#233044",
    rowheight=36,
    font=("Helvetica Neue", 12),
    borderwidth=0,
)
style.configure(
    "Catalogue.Treeview.Heading",
    background="#E8EEF6",
    foreground="#233044",
    font=("Helvetica Neue", 11, "bold"),
    padding=(12, 10),
    relief="flat",
)
style.map(
    "Catalogue.Treeview",
    background=[("selected", "#DCEBFF")],
    foreground=[("selected", "#172B4D")],
)

# Add a heading and a short explanation.
header = tk.Frame(window, bg="#17365D", padx=28, pady=22)
header.pack(fill="x")

tk.Label(
    header,
    text="Publisher catalogue",
    bg="#17365D",
    fg="#FFFFFF",
    font=("Helvetica Neue", 23, "bold"),
).pack(anchor="w")

tk.Label(
    header,
    text="Browse the publisher names and their source categories",
    bg="#17365D",
    fg="#D8E5F5",
    font=("Helvetica Neue", 12),
).pack(anchor="w", pady=(5, 0))

# Show the catalogue size and one count card for each category.
content = tk.Frame(window, bg="#F3F6FA", padx=24, pady=20)
content.pack(fill="both", expand=True)

cards = tk.Frame(content, bg="#F3F6FA")
cards.pack(fill="x", pady=(0, 18))

card_values = [("All publishers", len(outlets))]
card_values.extend(counts.most_common())

for index, (category, number) in enumerate(card_values):
    card = tk.Frame(
        cards,
        bg="#FFFFFF",
        padx=14,
        pady=12,
        highlightbackground="#DCE3ED",
        highlightthickness=1,
    )
    card.grid(row=0, column=index, sticky="ew", padx=(0, 10))
    cards.grid_columnconfigure(index, weight=1)

    tk.Label(
        card,
        text=category,
        bg="#FFFFFF",
        fg="#58677A",
        font=("Helvetica Neue", 10),
        wraplength=170,
        justify="left",
    ).pack(anchor="w")
    tk.Label(
        card,
        text=str(number),
        bg="#FFFFFF",
        fg="#17365D",
        font=("Helvetica Neue", 22, "bold"),
    ).pack(anchor="w", pady=(3, 0))

# Add a search box above the table.
search_row = tk.Frame(content, bg="#F3F6FA")
search_row.pack(fill="x", pady=(0, 9))

tk.Label(
    search_row,
    text="Search publishers",
    bg="#F3F6FA",
    fg="#233044",
    font=("Helvetica Neue", 11, "bold"),
).pack(side="left", padx=(0, 12))

search_text = tk.StringVar()
search_box = ttk.Entry(search_row, textvariable=search_text, font=("Helvetica Neue", 12))
search_box.pack(side="left", fill="x", expand=True, ipady=5)

# Put the table and both scrollbars in one frame.
table_frame = tk.Frame(content, bg="#FFFFFF", highlightbackground="#DCE3ED", highlightthickness=1)
table_frame.pack(fill="both", expand=True)

table = ttk.Treeview(
    table_frame,
    columns=("name", "category"),
    show="headings",
    style="Catalogue.Treeview",
    selectmode="browse",
)
table.heading("name", text="PUBLISHER", anchor="w")
table.heading("category", text="SOURCE CATEGORY", anchor="w")
table.column("name", width=430, minwidth=220, anchor="w")
table.column("category", width=300, minwidth=200, anchor="w")
table.tag_configure("even", background="#FFFFFF")
table.tag_configure("odd", background="#F8FAFC")

vertical_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
horizontal_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=table.xview)
table.configure(yscrollcommand=vertical_scroll.set, xscrollcommand=horizontal_scroll.set)

table.grid(row=0, column=0, sticky="nsew")
vertical_scroll.grid(row=0, column=1, sticky="ns")
horizontal_scroll.grid(row=1, column=0, sticky="ew")
table_frame.grid_rowconfigure(0, weight=1)
table_frame.grid_columnconfigure(0, weight=1)

# Filter the visible rows as the user types.
status = tk.Label(
    content,
    text="",
    bg="#F3F6FA",
    fg="#58677A",
    font=("Helvetica Neue", 10),
)
status.pack(anchor="w", pady=(9, 0))


def show_publishers(*_args):
    """Refresh the table using the current search text."""
    query = search_text.get().strip().casefold()
    matches = [
        row
        for row in outlets
        if query in row["canonical_name"].casefold()
        or query in row["source_type"].casefold()
    ]

    table.delete(*table.get_children())
    for index, row in enumerate(matches):
        table.insert(
            "",
            "end",
            values=(row["canonical_name"], row["source_type"]),
            tags=("even" if index % 2 == 0 else "odd",),
        )

    status.config(text=f"Showing {len(matches)} of {len(outlets)} publishers")


search_text.trace_add("write", show_publishers)
show_publishers()
search_box.focus_set()

window.mainloop()
