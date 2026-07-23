"""
app.py  –  Thaagam Foundation Receipt Generator UI
"""

from __future__ import annotations

import tkinter as tk
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageTk

from services.receipt_id import generate_receipt_id
from services.receipt_image import generate_receipt_image

# ── Brand colours ────────────────────────────────────────────────────────────
C_DARK   = "#1c1c1c"
C_RED    = "#cc0000"
C_WHITE  = "#ffffff"
C_LIGHT  = "#f5f5f5"
C_GREY   = "#888888"
C_BORDER = "#dddddd"
C_GREEN  = "#2e7d32"


class ReceiptApp:

    def __init__(self) -> None:
        self.window = tk.Tk()
        self.window.title("Thaagam Foundation – Receipt Generator")
        self.window.geometry("620x520")
        self.window.resizable(False, False)
        self.window.configure(bg=C_LIGHT)

        self._build_ui()

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        # ── Header bar ──────────────────────────────────────────────────────
        header = tk.Frame(self.window, bg=C_DARK, height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="THAAGAM",
            font=("Arial Black", 22, "bold"),
            fg=C_WHITE,
            bg=C_DARK,
        ).pack(side="left", padx=(24, 0), pady=12)

        tk.Label(
            header,
            text="FOUNDATION",
            font=("Arial Narrow", 10),
            fg=C_GREY,
            bg=C_DARK,
        ).pack(side="left", padx=(6, 0), pady=(28, 0))

        tk.Label(
            header,
            text="Donation Receipt Generator",
            font=("Arial", 11),
            fg=C_GREY,
            bg=C_DARK,
        ).pack(side="right", padx=24)

        # ── Body card ────────────────────────────────────────────────────────
        card = tk.Frame(self.window, bg=C_WHITE, padx=36, pady=28,
                        relief="flat", bd=0)
        card.pack(fill="both", expand=True, padx=24, pady=20)

        def label(parent, text: str, row: int, col: int = 0) -> None:
            tk.Label(
                parent, text=text,
                font=("Arial", 10),
                fg=C_GREY, bg=C_WHITE, anchor="w",
            ).grid(row=row, column=col, sticky="w", pady=(0, 2))

        def entry(parent, row: int, col: int = 0, span: int = 2, w: int = 38):
            e = tk.Entry(
                parent,
                width=w,
                font=("Arial", 12),
                relief="flat",
                bd=0,
                highlightthickness=1,
                highlightbackground=C_BORDER,
                highlightcolor=C_RED,
                bg=C_LIGHT,
            )
            e.grid(row=row, column=col, columnspan=span,
                   sticky="ew", ipady=7, pady=(0, 14))
            return e

        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=1)

        label(card, "Donor Name",        row=0)
        self.name_entry   = entry(card, row=1, span=2)

        label(card, "Donation Amount (Rs)", row=2)
        self.amount_entry = entry(card, row=3, span=2)

        label(card, "Item", row=4)
        self.bottle_entry = entry(card, row=5, span=1, w=14)

        # Receipt ID + Date side by side
        info_frame = tk.Frame(card, bg=C_WHITE)
        info_frame.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(0, 18))

        tk.Label(info_frame, text="Receipt ID", font=("Arial", 10),
                 fg=C_GREY, bg=C_WHITE).grid(row=0, column=0, sticky="w", padx=(0, 40))
        tk.Label(info_frame, text="Date", font=("Arial", 10),
                 fg=C_GREY, bg=C_WHITE).grid(row=0, column=1, sticky="w")

        self.receipt_id_label = tk.Label(
            info_frame, text="—",
            font=("Arial", 12, "bold"), fg=C_RED, bg=C_WHITE,
        )
        self.receipt_id_label.grid(row=1, column=0, sticky="w", padx=(0, 40))

        self.date_label = tk.Label(
            info_frame,
            text=datetime.now().strftime("%d-%m-%Y"),
            font=("Arial", 12), fg=C_DARK, bg=C_WHITE,
        )
        self.date_label.grid(row=1, column=1, sticky="w")

        # Generate button
        btn = tk.Button(
            card,
            text="Generate Receipt",
            command=self._generate,
            font=("Arial", 12, "bold"),
            fg=C_WHITE,
            bg=C_RED,
            activebackground="#a00000",
            activeforeground=C_WHITE,
            relief="flat",
            cursor="hand2",
            padx=24,
            pady=10,
        )
        btn.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        self.status_label = tk.Label(
            card, text="",
            font=("Arial", 10), fg=C_GREEN, bg=C_WHITE,
        )
        self.status_label.grid(row=8, column=0, columnspan=2, sticky="w")

        # ── Footer bar ───────────────────────────────────────────────────────
        footer = tk.Frame(self.window, bg=C_DARK, height=28)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        tk.Label(
            footer,
            text="www.thaagam.org  |  [+91] 8069169691",
            font=("Arial", 9),
            fg=C_GREY,
            bg=C_DARK,
        ).pack(side="right", padx=16)

    # ── Actions ───────────────────────────────────────────────────────────────

    def _generate(self) -> None:
        name         = self.name_entry.get().strip()   or "Donor"
        amount       = self.amount_entry.get().strip() or "0"
        bottle_count = self.bottle_entry.get().strip() or "0"
        receipt_id   = generate_receipt_id()
        today        = datetime.now().strftime("%d-%m-%Y")

        self.status_label.config(text="Generating…", fg=C_GREY)
        self.window.update_idletasks()

        generate_receipt_image(name, amount, bottle_count, receipt_id, today)

        self.receipt_id_label.config(text=receipt_id)
        self.date_label.config(text=today)
        self.status_label.config(
            text=f"✓  Receipt {receipt_id} saved to receipts/", fg=C_GREEN,
        )

        preview_path = Path("receipts") / f"{receipt_id}.png"
        if preview_path.exists():
            self._show_preview(preview_path, receipt_id, duration_ms=30_000)

    # ── Preview popup ─────────────────────────────────────────────────────────

    def _show_preview(
        self,
        image_path: Path,
        receipt_id: str,
        duration_ms: int = 30_000,
    ) -> None:
        """
        Popup with:
          • receipt image scaled to fit the screen
          • live countdown bar + seconds label
          • Close button
        """
        COUNTDOWN_SECS = duration_ms // 1000

        top = tk.Toplevel(self.window)
        top.title(f"Receipt Preview  –  {receipt_id}")
        top.configure(bg=C_DARK)
        top.attributes("-topmost", True)
        top.resizable(False, False)

        screen_w = self.window.winfo_screenwidth()
        screen_h = self.window.winfo_screenheight()

        # ── Load + scale image ─────────────────────────────────────────────
        with Image.open(image_path) as pil_img:
            pil = pil_img.convert("RGB")
            max_w = int(screen_w * 0.88)
            max_h = int(screen_h * 0.72)
            pil.thumbnail((max_w, max_h), Image.LANCZOS)
            pil_copy = pil.copy()

        photo = ImageTk.PhotoImage(pil_copy)

        # ── Image display ──────────────────────────────────────────────────
        img_frame = tk.Frame(top, bg=C_DARK, padx=12, pady=12)
        img_frame.pack()

        img_label = tk.Label(img_frame, image=photo, bg=C_DARK)
        img_label.image = photo       # keep reference
        img_label.pack()

        # ── Bottom toolbar ─────────────────────────────────────────────────
        toolbar = tk.Frame(top, bg=C_DARK, padx=12, pady=8)
        toolbar.pack(fill="x")

        # Countdown label  (left)
        countdown_var = tk.StringVar(value=f"Closing in {COUNTDOWN_SECS}s")
        countdown_lbl = tk.Label(
            toolbar,
            textvariable=countdown_var,
            font=("Arial", 10),
            fg=C_GREY,
            bg=C_DARK,
        )
        countdown_lbl.pack(side="left")

        # Close button  (right)
        close_btn = tk.Button(
            toolbar,
            text="✕  Close",
            command=top.destroy,
            font=("Arial", 10, "bold"),
            fg=C_WHITE,
            bg="#444444",
            activebackground=C_RED,
            activeforeground=C_WHITE,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=5,
        )
        close_btn.pack(side="right")

        # Progress bar canvas  (full width, between image and toolbar)
        BAR_H = 5
        bar_canvas = tk.Canvas(
            top, height=BAR_H, bg="#333333", highlightthickness=0,
        )
        bar_canvas.pack(fill="x", padx=12)

        # We need the actual canvas width after packing
        top.update_idletasks()

        # ── Center window ──────────────────────────────────────────────────
        w = top.winfo_width()
        h = top.winfo_height()
        x = (screen_w - w) // 2
        y = (screen_h - h) // 2
        top.geometry(f"{w}x{h}+{x}+{y}")
        top.update_idletasks()

        bar_w = bar_canvas.winfo_width()
        progress_bar = bar_canvas.create_rectangle(
            0, 0, bar_w, BAR_H, fill=C_RED, outline="",
        )

        # ── Tick every 100 ms ──────────────────────────────────────────────
        total_ticks  = duration_ms // 100
        ticks_left   = [total_ticks]   # mutable container so closure can mutate

        def _tick() -> None:
            if not top.winfo_exists():
                return
            ticks_left[0] -= 1
            fraction = ticks_left[0] / total_ticks

            # update bar
            bw = bar_canvas.winfo_width()
            bar_canvas.coords(progress_bar, 0, 0, int(bw * fraction), BAR_H)

            # update countdown text (update every second)
            secs_left = max(0, round(ticks_left[0] * 100 / 1000))
            countdown_var.set(f"Closing in {secs_left}s")

            if ticks_left[0] <= 0:
                top.destroy()
            else:
                top.after(100, _tick)

        top.after(100, _tick)

    # ── Entry point ───────────────────────────────────────────────────────────

    def run(self) -> None:
        self.window.mainloop()
