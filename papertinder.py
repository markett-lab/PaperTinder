#!/usr/bin/env python3
"""
PaperTinder — Swipe through papers for systematic review screening.
Drag a CSV onto the app or open via file dialog.
Right arrow = include (1), Left arrow = exclude (0).
"""

import csv
import sys
import os
import tkinter as tk
from tkinter import filedialog, messagebox


class PaperTinder:
    def __init__(self, root):
        self.root = root
        self.root.title("PaperTinder")
        self.root.configure(bg="#1a1a2e")
        self.root.geometry("900x700")
        self.root.minsize(700, 500)

        self.papers = []
        self.current_index = 0
        self.decisions = {}  # index -> 0 or 1
        self.csv_path = None

        # Check for command-line file argument (drag onto icon)
        if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
            self.root.after(100, lambda: self.load_csv(sys.argv[1]))
            self._build_review_ui()
        else:
            self._build_drop_ui()

        self.root.bind("<Left>", self._on_left)
        self.root.bind("<Right>", self._on_right)
        self.root.bind("<Command-z>", self._on_undo)
        self.root.bind("<Command-s>", self._on_save)

    # ── Drop / open screen ───────────────────────────────────────────

    def _build_drop_ui(self):
        self._clear()
        frame = tk.Frame(self.root, bg="#1a1a2e")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            frame, text="PaperTinder", font=("Helvetica Neue", 36, "bold"),
            fg="#e94560", bg="#1a1a2e"
        ).pack(pady=(0, 10))

        tk.Label(
            frame, text="Screen papers for systematic review",
            font=("Helvetica Neue", 16), fg="#a0a0b0", bg="#1a1a2e"
        ).pack(pady=(0, 40))

        btn = tk.Button(
            frame, text="Open CSV File", font=("Helvetica Neue", 18),
            fg="white", bg="#e94560", activebackground="#c73650",
            activeforeground="white", relief="flat", padx=30, pady=12,
            cursor="hand2", command=self._open_file_dialog
        )
        btn.pack(pady=(0, 20))

        tk.Label(
            frame, text="CSV must contain columns: Title, Abstract, Year, Journal",
            font=("Helvetica Neue", 12), fg="#555570", bg="#1a1a2e"
        ).pack()

    def _open_file_dialog(self):
        path = filedialog.askopenfilename(
            title="Select CSV file",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if path:
            self.load_csv(path)

    # ── Review UI ────────────────────────────────────────────────────

    def _build_review_ui(self):
        self._clear()

        # Top bar
        top = tk.Frame(self.root, bg="#16213e", height=50)
        top.pack(fill="x")
        top.pack_propagate(False)

        self.progress_label = tk.Label(
            top, text="", font=("Helvetica Neue", 13),
            fg="#a0a0b0", bg="#16213e"
        )
        self.progress_label.pack(side="left", padx=20)

        self.score_label = tk.Label(
            top, text="", font=("Helvetica Neue", 13),
            fg="#a0a0b0", bg="#16213e"
        )
        self.score_label.pack(side="right", padx=20)

        save_btn = tk.Button(
            top, text="Save & Quit", font=("Helvetica Neue", 12),
            fg="white", bg="#e94560", activebackground="#c73650",
            relief="flat", padx=12, pady=4, cursor="hand2",
            command=self._save_and_quit
        )
        save_btn.pack(side="right", padx=10)

        undo_btn = tk.Button(
            top, text="Undo (⌘Z)", font=("Helvetica Neue", 12),
            fg="white", bg="#0f3460", activebackground="#1a4a80",
            relief="flat", padx=12, pady=4, cursor="hand2",
            command=lambda: self._on_undo(None)
        )
        undo_btn.pack(side="right", padx=5)

        # Card area (scrollable)
        container = tk.Frame(self.root, bg="#1a1a2e")
        container.pack(fill="both", expand=True, padx=40, pady=20)

        self.canvas = tk.Canvas(container, bg="#1a1a2e", highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.card_frame = tk.Frame(self.canvas, bg="#16213e")

        self.card_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.card_frame, anchor="nw"
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Resize card to fill width
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        # Mousewheel scroll
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Card contents
        pad = 30

        self.title_label = tk.Label(
            self.card_frame, text="", font=("Helvetica Neue", 22, "bold"),
            fg="white", bg="#16213e", wraplength=700, justify="left",
            anchor="w"
        )
        self.title_label.pack(fill="x", padx=pad, pady=(pad, 15))

        sep1 = tk.Frame(self.card_frame, bg="#2a2a4a", height=1)
        sep1.pack(fill="x", padx=pad)

        self.abstract_label = tk.Label(
            self.card_frame, text="", font=("Helvetica Neue", 15),
            fg="#c0c0d0", bg="#16213e", wraplength=700, justify="left",
            anchor="nw"
        )
        self.abstract_label.pack(fill="x", padx=pad, pady=20)

        sep2 = tk.Frame(self.card_frame, bg="#2a2a4a", height=1)
        sep2.pack(fill="x", padx=pad)

        meta_frame = tk.Frame(self.card_frame, bg="#16213e")
        meta_frame.pack(fill="x", padx=pad, pady=(15, pad))

        self.journal_label = tk.Label(
            meta_frame, text="", font=("Helvetica Neue", 13, "italic"),
            fg="#e94560", bg="#16213e", anchor="w"
        )
        self.journal_label.pack(side="left")

        self.year_label = tk.Label(
            meta_frame, text="", font=("Helvetica Neue", 13),
            fg="#a0a0b0", bg="#16213e", anchor="e"
        )
        self.year_label.pack(side="right")

        # Bottom hint bar
        hint = tk.Frame(self.root, bg="#1a1a2e")
        hint.pack(fill="x", pady=(0, 15))

        self.swipe_hint = tk.Label(
            hint,
            text="← Exclude   |   Include →",
            font=("Helvetica Neue", 14), fg="#555570", bg="#1a1a2e"
        )
        self.swipe_hint.pack()

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
        wraplength = max(event.width - 80, 300)
        self.title_label.configure(wraplength=wraplength)
        self.abstract_label.configure(wraplength=wraplength)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(-1 * event.delta, "units")

    # ── CSV loading ──────────────────────────────────────────────────

    @staticmethod
    def _detect_encoding(path):
        """Try common encodings and return the first that works."""
        for enc in ("utf-8-sig", "utf-8", "latin-1", "cp1252", "iso-8859-1"):
            try:
                with open(path, newline="", encoding=enc) as f:
                    f.read(4096)
                return enc
            except (UnicodeDecodeError, UnicodeError):
                continue
        return "utf-8"

    @staticmethod
    def _parse_header(path, encoding, delimiter):
        """Read header with given delimiter, return cleaned field names."""
        with open(path, newline="", encoding=encoding) as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            if reader.fieldnames is None:
                return None
            return [c.strip().strip("\r\n") for c in reader.fieldnames]

    @staticmethod
    def _find_delimiter(path, encoding):
        """Find the right delimiter by checking which one produces the
        required columns.  Falls back to Sniffer, then brute-force."""
        required = {"title", "abstract", "year", "journal"}

        # 1. Try Sniffer first
        sniffed = None
        try:
            with open(path, newline="", encoding=encoding) as f:
                sample = f.read(8192)
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
            sniffed = dialect.delimiter
        except csv.Error:
            pass

        # Build candidate list: sniffed first, then all common ones
        candidates = []
        if sniffed:
            candidates.append(sniffed)
        for d in (",", ";", "\t", "|"):
            if d not in candidates:
                candidates.append(d)

        # 2. Return first delimiter whose header contains all required cols
        for delim in candidates:
            fields = PaperTinder._parse_header(path, encoding, delim)
            if fields is None:
                continue
            lower_fields = {f.lower() for f in fields}
            if required.issubset(lower_fields):
                return delim

        # 3. Nothing matched — return sniffed or comma as last resort
        return sniffed or ","

    def load_csv(self, path):
        self.csv_path = path
        required = {"title", "abstract", "year", "journal"}
        try:
            encoding = self._detect_encoding(path)
            delimiter = self._find_delimiter(path, encoding)
            self._file_encoding = encoding
            self._file_delimiter = delimiter

            with open(path, newline="", encoding=encoding) as f:
                reader = csv.DictReader(f, delimiter=delimiter)
                if reader.fieldnames is None:
                    raise ValueError("Empty CSV file.")
                # Strip whitespace / BOM / carriage returns from column names
                clean_fields = [
                    c.strip().strip("\r\n") for c in reader.fieldnames
                ]
                reader.fieldnames = clean_fields
                col_map = {c.lower().strip(): c for c in clean_fields}
                for req in required:
                    if req not in col_map:
                        raise ValueError(
                            f"Missing required column: '{req}'\n"
                            f"Found columns: {clean_fields}\n"
                            f"Detected delimiter: '{repr(delimiter)}'"
                        )

                self.papers = []
                for row in reader:
                    # Clean values: strip whitespace and carriage returns
                    cleaned = {}
                    for k, v in row.items():
                        if k is None:
                            continue
                        ck = k.strip().strip("\r\n")
                        cv = v.strip().strip("\r\n") if v else v
                        cleaned[ck] = cv
                    self.papers.append({
                        "title": cleaned.get(col_map["title"]) or "(no title)",
                        "abstract": cleaned.get(col_map["abstract"]) or "(no abstract)",
                        "year": cleaned.get(col_map["year"]) or "—",
                        "journal": cleaned.get(col_map["journal"]) or "—",
                        "_raw": cleaned,
                        "_fieldnames": clean_fields,
                    })
        except Exception as e:
            messagebox.showerror("Error loading CSV", str(e))
            return

        if not self.papers:
            messagebox.showinfo("Empty", "No papers found in file.")
            return

        # Check for existing screening column to resume
        if "screened" in {c.lower() for c in self.papers[0]["_raw"]}:
            screened_col = next(
                c for c in self.papers[0]["_raw"] if c.lower() == "screened"
            )
            for i, p in enumerate(self.papers):
                val = p["_raw"].get(screened_col, "")
                if val in ("0", "1"):
                    self.decisions[i] = int(val)

            # Jump to first unscreened paper
            first_unscreened = next(
                (i for i in range(len(self.papers)) if i not in self.decisions),
                len(self.papers)
            )
            self.current_index = first_unscreened

        self._build_review_ui()
        self._show_current()
        self.root.title(f"PaperTinder — {os.path.basename(path)}")

    # ── Display ──────────────────────────────────────────────────────

    def _show_current(self):
        if self.current_index >= len(self.papers):
            self._show_done()
            return

        p = self.papers[self.current_index]
        self.title_label.config(text=p["title"])
        self.abstract_label.config(text=p["abstract"])
        self.year_label.config(text=str(p["year"]))
        self.journal_label.config(text=p["journal"])

        included = sum(1 for v in self.decisions.values() if v == 1)
        excluded = sum(1 for v in self.decisions.values() if v == 0)
        total = len(self.papers)

        self.progress_label.config(
            text=f"Paper {self.current_index + 1} of {total}"
        )
        self.score_label.config(
            text=f"Included: {included}  |  Excluded: {excluded}"
        )
        self.swipe_hint.config(text="← Exclude   |   Include →")

        # Scroll back to top
        self.canvas.yview_moveto(0)

    def _show_done(self):
        included = sum(1 for v in self.decisions.values() if v == 1)
        excluded = sum(1 for v in self.decisions.values() if v == 0)
        self.title_label.config(text="All done!")
        self.abstract_label.config(
            text=f"You screened {len(self.decisions)} papers.\n\n"
                 f"Included: {included}\nExcluded: {excluded}\n\n"
                 f"Press ⌘S or click 'Save & Quit' to save results."
        )
        self.year_label.config(text="")
        self.journal_label.config(text="")
        self.progress_label.config(
            text=f"Done — {len(self.decisions)} / {len(self.papers)}"
        )
        self.swipe_hint.config(text="⌘S to save  |  ⌘Z to undo last")

    # ── Key handlers ─────────────────────────────────────────────────

    def _on_right(self, event):
        if not self.papers or self.current_index >= len(self.papers):
            return
        self._flash_decision("INCLUDE", "#00b894")
        self.decisions[self.current_index] = 1
        self.current_index += 1
        self.root.after(150, self._show_current)

    def _on_left(self, event):
        if not self.papers or self.current_index >= len(self.papers):
            return
        self._flash_decision("EXCLUDE", "#e94560")
        self.decisions[self.current_index] = 0
        self.current_index += 1
        self.root.after(150, self._show_current)

    def _on_undo(self, event):
        if self.current_index > 0:
            self.current_index -= 1
            self.decisions.pop(self.current_index, None)
            self._show_current()

    def _flash_decision(self, text, color):
        flash = tk.Label(
            self.root, text=text, font=("Helvetica Neue", 48, "bold"),
            fg=color, bg="#1a1a2e"
        )
        flash.place(relx=0.5, rely=0.5, anchor="center")
        self.root.after(150, flash.destroy)

    # ── Save ─────────────────────────────────────────────────────────

    def _on_save(self, event=None):
        self._save_csv()

    def _save_and_quit(self):
        self._save_csv()
        self.root.destroy()

    def _save_csv(self):
        if not self.csv_path or not self.papers:
            return

        fieldnames = list(self.papers[0]["_raw"].keys())
        # Add screened column if not present
        screened_col = None
        for f in fieldnames:
            if f.lower() == "screened":
                screened_col = f
                break
        if screened_col is None:
            screened_col = "screened"
            fieldnames.append(screened_col)

        # Build output path
        base, ext = os.path.splitext(self.csv_path)
        out_path = f"{base}_screened{ext}"

        delimiter = getattr(self, "_file_delimiter", ",")
        encoding = getattr(self, "_file_encoding", "utf-8")

        try:
            with open(out_path, "w", newline="", encoding=encoding) as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames,
                                        delimiter=delimiter)
                writer.writeheader()
                for i, paper in enumerate(self.papers):
                    row = dict(paper["_raw"])
                    if i in self.decisions:
                        row[screened_col] = str(self.decisions[i])
                    else:
                        row[screened_col] = ""
                    writer.writerow(row)
            messagebox.showinfo(
                "Saved",
                f"Saved to:\n{out_path}\n\n"
                f"Screened: {len(self.decisions)} / {len(self.papers)}"
            )
        except Exception as e:
            messagebox.showerror("Save error", str(e))

    # ── Util ─────────────────────────────────────────────────────────

    def _clear(self):
        for w in self.root.winfo_children():
            w.destroy()


def main():
    root = tk.Tk()
    # macOS-specific: handle open-file events (drag onto Dock icon)
    try:
        root.createcommand("::tk::mac::OpenDocument", lambda *args: app.load_csv(args[0]))
    except Exception:
        pass
    app = PaperTinder(root)
    root.mainloop()


if __name__ == "__main__":
    main()
