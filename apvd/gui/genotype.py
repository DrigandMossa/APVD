"""The pigment genotype window: enter or load a panel, see the phenotype, take a suggestion."""

import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional

from ..genotype.advice import basis_text, recommend
from ..genotype.analysis import analyze_pigment
from ..genotype.panel import parse_panel
from ..genotype.report import example_panel_text, pigment_report
from ..model import PigmentResult, Recommendation
from ..parts.species import SPECIES, WANTS, locus_genotypes, species_loci


class PanelWindow:
    """Enter a genotype per locus (or load a panel file), then read the phenotype and the
    suggested designs.  'Use this suggestion' sets the main designer, exactly as the
    aneuploidy window does in the CVD program this is built on."""

    def __init__(self, app) -> None:
        self.app = app
        self.result: Optional[PigmentResult] = None
        self.recs: List[Recommendation] = []
        self.rows: Dict[str, tk.StringVar] = {}
        self.top = top = tk.Toplevel(app.root)
        top.title("Pigment genotype panel")
        top.geometry("1000x700")
        top.transient(app.root)
        self.bold = tkfont.nametofont("TkDefaultFont").copy()
        self.bold.configure(weight="bold")
        self.species = tk.StringVar(value=app.var["species"].get())
        self.animal = tk.StringVar(value="")
        self.want = tk.StringVar(value=list(WANTS.values())[0])
        top.columnconfigure(1, weight=1)
        top.rowconfigure(0, weight=1)

        left = ttk.Frame(top, padding=(10, 10))
        left.grid(row=0, column=0, sticky="ns")
        head = ttk.Frame(left)
        head.pack(fill="x")
        ttk.Label(head, text="Species").pack(side="left")
        box = ttk.Combobox(head, textvariable=self.species, values=list(SPECIES), state="readonly", width=8)
        box.pack(side="left", padx=6)
        box.bind("<<ComboboxSelected>>", lambda _e: self.build_rows())
        ttk.Label(left, text="Animal name (optional)").pack(anchor="w", pady=(8, 0))
        ttk.Entry(left, textvariable=self.animal, width=28).pack(anchor="w")
        ttk.Label(left, text="What do you want to change?").pack(anchor="w", pady=(8, 0))
        ttk.Combobox(left, textvariable=self.want, values=list(WANTS.values()), state="readonly",
                     width=34).pack(anchor="w")
        self.loci_frame = ttk.LabelFrame(left, text="Genotype per locus", padding=(8, 6))
        self.loci_frame.pack(fill="both", expand=True, pady=(10, 6))
        buttons = ttk.Frame(left)
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Load panel file...", command=self.load_panel).pack(side="left")
        ttk.Button(buttons, text="Example panel", command=self.load_example).pack(side="left", padx=6)
        ttk.Button(left, text="Analyse", command=self.analyse).pack(fill="x", pady=(8, 0))

        right = ttk.Frame(top, padding=(0, 10, 10, 10))
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=3)
        right.rowconfigure(2, weight=2)
        self.text = tk.Text(right, wrap="word", state="disabled", relief="flat", padx=8, pady=6)
        sb = ttk.Scrollbar(right, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=sb.set)
        self.text.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        ttk.Label(right, text="Suggested designs", font=self.bold).grid(row=1, column=0, sticky="w", pady=(8, 2))
        listing = ttk.Frame(right)
        listing.grid(row=2, column=0, columnspan=2, sticky="nsew")
        listing.columnconfigure(0, weight=1)
        listing.rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(listing, columns=("gene", "where", "strategy"), height=6, selectmode="browse")
        for col, label, width, stretch in (("#0", "Suggestion", 300, True), ("gene", "Payload", 110, False),
                                           ("where", "Compartment", 100, False), ("strategy", "Strategy", 200, False)):
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, stretch=stretch)
        tsb = ttk.Scrollbar(listing, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        tsb.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<<TreeviewSelect>>", self.show_reason)
        self.reason = ttk.Label(right, wraplength=620, justify="left", foreground="#587083")
        self.reason.grid(row=3, column=0, columnspan=2, sticky="w", pady=(6, 6))
        row = ttk.Frame(right)
        row.grid(row=4, column=0, columnspan=2, sticky="ew")
        ttk.Button(row, text="Use this suggestion in the designer", command=self.use).pack(side="left")
        ttk.Button(row, text="Save report...", command=self.save).pack(side="left", padx=6)
        ttk.Button(row, text="Close", command=top.destroy).pack(side="right")
        self.build_rows()

    # ---- panel entry ---------------------------------------------------
    def build_rows(self) -> None:
        for child in self.loci_frame.winfo_children():
            child.destroy()
        self.rows = {}
        species = self.species.get()
        for i, locus in enumerate(species_loci(species)):
            ttk.Label(self.loci_frame, text=locus).grid(row=i, column=0, sticky="w", pady=1)
            values = ["(not tested)"] + locus_genotypes(species, locus)
            var = tk.StringVar(value=values[1])
            ttk.Combobox(self.loci_frame, textvariable=var, values=values, state="readonly",
                         width=14).grid(row=i, column=1, sticky="e", padx=(8, 0), pady=1)
            self.rows[locus] = var

    def panel_rows(self):
        return [(locus, var.get()) for locus, var in self.rows.items() if var.get() != "(not tested)"]

    def load_panel(self) -> None:
        path = filedialog.askopenfilename(title="Open a genotype panel", filetypes=[
            ("Panel files", "*.tsv *.csv *.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                rows, species, animal, notes = parse_panel(fh.read(), None, None)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Could not read the panel", str(exc))
            return
        self.species.set(species)
        self.build_rows()
        self.animal.set(animal)
        self.apply_rows(rows)
        if notes:
            messagebox.showinfo("Panel notes", "\n".join(notes))
        self.analyse()

    def load_example(self) -> None:
        rows, species, animal, _notes = parse_panel(example_panel_text(self.species.get()))
        self.species.set(species)
        self.build_rows()
        self.animal.set(animal or "example")
        self.apply_rows(rows)
        self.analyse()

    def apply_rows(self, rows) -> None:
        from ..parts.species import match_genotype, match_locus
        for raw_locus, raw_geno in rows:
            key = match_locus(self.species.get(), raw_locus)
            if key is None or key not in self.rows:
                continue
            hit = match_genotype(self.species.get(), key, raw_geno)
            self.rows[key].set(hit[0] if hit else "(not tested)")

    # ---- analysis ------------------------------------------------------
    def analyse(self) -> None:
        rows = self.panel_rows()
        if not rows:
            messagebox.showinfo("No genotypes", "Choose a genotype for at least one locus.")
            return
        want = next((k for k, v in WANTS.items() if v == self.want.get()), "")
        try:
            self.result = analyze_pigment(rows, self.species.get(), self.animal.get().strip())
            self.recs = recommend(self.result, want)
        except ValueError as exc:
            messagebox.showerror("Could not analyse the panel", str(exc))
            return
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", pigment_report(self.result, self.recs, want))
        self.text.configure(state="disabled")
        self.tree.delete(*self.tree.get_children())
        for i, r in enumerate(self.recs):
            self.tree.insert("", "end", iid=str(i), text="%d. %s" % (i + 1, r.title),
                             values=(r.gene, r.compartment, r.strategy))
        if self.recs:
            self.tree.selection_set("0")
            self.show_reason()

    def current(self) -> Optional[Recommendation]:
        sel = self.tree.selection()
        return self.recs[int(sel[0])] if sel else None

    def show_reason(self, _event=None) -> None:
        rec = self.current()
        if rec:
            text = rec.reason
            if rec.reversible:
                text += "  Reversibility: " + rec.reversible
            self.reason.configure(text=text)

    def use(self) -> None:
        rec = self.current()
        if rec is None or self.result is None:
            messagebox.showinfo("Choose a suggestion", "Select a suggestion in the list first.")
            return
        self.app.apply_recommendation(rec, basis_text(self.result, rec), self.result.species)
        self.top.destroy()

    def save(self) -> None:
        if self.result is None:
            return
        path = filedialog.asksaveasfilename(title="Save the pigment report", defaultextension=".txt",
                                            initialfile="pigment_report.txt")
        if not path:
            return
        want = next((k for k, v in WANTS.items() if v == self.want.get()), "")
        try:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(pigment_report(self.result, self.recs, want))
        except OSError as exc:
            messagebox.showerror("Could not write the file", str(exc))
            return
        self.app.set_status("Saved the pigment report to %s" % path)
