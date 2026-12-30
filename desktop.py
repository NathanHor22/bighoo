"""Desktop evaluation UI. All text stays on this computer."""
import ctypes
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk

from translation import LocalMT, PhraseBank, interpret


class Tester:
    def __init__(self, root):
        self.root, self.bank, self.engine = root, PhraseBank(), LocalMT()
        self.busy = False
        self.messages = queue.Queue()
        self.sample_index = 0
        self.source = tk.StringVar(value="Rohingya")
        self.malay = tk.BooleanVar(value=True)
        self.info = tk.StringVar()
        self.status = tk.StringVar()
        root.title("Bighoo    /    Translation bench")
        root.configure(bg="#f3f6f8")
        root.minsize(620, 530)
        root.geometry("790x650")
        root.option_add("*Font", "{Segoe UI} 11")
        self.page = tk.Frame(root, bg="#f3f6f8", padx=24, pady=16)
        self.page.pack(fill="both", expand=True)
        def label(parent, text, size, fg="#182e42", bold=False):
            return tk.Label(parent, text=text, bg=parent["bg"], fg=fg, anchor="w",
                            font=("Segoe UI", size, "bold" if bold else "normal"))
        top = tk.Frame(self.page, bg=self.page["bg"])
        top.pack(fill="x")
        label(top, "Translation bench", 19, bold=True).pack(side="left")
        label(top, "LOCAL   /   TEXT ONLY", 9, "#00766b", True).pack(side="right")
        label(self.page, "For testing only. Keep a qualified interpreter involved in consequential conversations.", 10, "#865009").pack(fill="x", pady=(1, 12))
        toolbar = tk.Frame(self.page, bg=self.page["bg"])
        toolbar.pack(fill="x")
        self.choose = ttk.Combobox(toolbar, state="readonly", values=["Rohingya", "Bangla", "English"],
                                   textvariable=self.source, width=14, font=("Segoe UI", 11))
        self.choose.pack(side="left", ipady=2)
        self.choose.bind("<<ComboboxSelected>>", self.change)
        self.example = ttk.Button(toolbar, text="Next example", command=self.next_example)
        self.example.pack(side="left", padx=(8,0), ipady=2)
        self.find = ttk.Button(toolbar, text="Browse phrases", command=self.browse)
        self.find.pack(side="left", padx=6, ipady=2)
        self.mscheck = tk.Checkbutton(toolbar, text="Include Malay", variable=self.malay,
                       command=self.clear, fg="#163249", bg=toolbar["bg"], activebackground=toolbar["bg"])
        self.mscheck.pack(side="right")
        self.help = label(self.page, "", 10, "#445e70")
        self.help.configure(textvariable=self.info, wraplength=700, justify="left")
        self.help.pack(fill="x", pady=(8, 4))
        self.entry = tk.Text(self.page, height=3, font=("Segoe UI", 14), wrap="word", undo=True,
                             padx=12, pady=9, relief="flat", highlightthickness=1,
                             highlightbackground="#bfd0db", highlightcolor="#087466")
        self.entry.pack(fill="x")
        self.entry.bind("<<Modified>>", self.modified)
        actions = tk.Frame(self.page, bg=self.page["bg"])
        actions.pack(fill="x", pady=11)
        self.action = tk.Button(actions, text="Translate", bg="#006b61", fg="white", relief="flat",
                            activebackground="#06574f", activeforeground="white", cursor="hand2",
                            command=self.submit, font=("Segoe UI", 11, "bold"), padx=18, pady=5)
        self.action.pack(side="left")
        self.notice = label(actions, "", 10, "#365363")
        self.notice.configure(textvariable=self.status, wraplength=505, justify="left")
        self.notice.pack(side="left", padx=(12, 0))
        self.fields = []
        for title in ("ENGLISH    /    INTERMEDIATE TEXT", "BAHASA MELAYU    /    FROM ENGLISH"):
            card = tk.Frame(self.page, bg="white", padx=13, pady=8)
            card.pack(fill="both", expand=True, pady=(0, 8))
            label(card, title, 9, "#00766b", True).pack(fill="x")
            txt = tk.Text(card, font=("Segoe UI", 13), height=2, wrap="word", state="disabled",
                          fg="#172e41", bg="white", highlightthickness=0, relief="flat")
            txt.pack(fill="both", expand=True, pady=(5, 0))
            self.fields.append(txt)
        label(self.page, "Rohingya phrases © CLEAR Global · CC BY 4.0    /    Machine drafts by Hy-MT2 1.8B", 9, "#4e6371").pack(fill="x")
        root.bind("<Control-Return>", self.submit)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.change()
        root.after(120, self.poll)

    def show(self, english="", malay="", status=""):
        for box, text in zip(self.fields, (english, malay)):
            box.configure(state="normal")
            box.delete("1.0", "end")
            box.insert("1.0", text)
            box.configure(state="disabled")
        self.status.set(status)

    def clear(self):
        if not self.busy:
            self.show()

    def modified(self, _):
        if self.entry.edit_modified():
            self.entry.edit_modified(False)
            self.clear()

    def set_text(self, text):
        self.entry.delete("1.0", "end")
        self.entry.insert("1.0", text)
        self.entry.edit_modified(False)
        self.clear()

    def change(self, *_):
        self.sample_index = 0
        source = self.source.get()
        self.find.configure(state="normal" if source=="Rohingya" else "disabled")
        self.info.set({"Rohingya":"Exact match only. Keep spelling, case, * and punctuation. Unknown phrases are withheld.",
            "Bangla":"Enter Bengali script. Verify names, negations and pronouns against the source.",
            "English":"Check the second stage using an English sentence you trust."}[source])
        self.next_example()

    def next_example(self):
        items = {"Rohingya": ["Melissa hoRe?", "Ek minith entezar goro.", "Hakiki ki oyede aa*i no'zani.",
                              "Aa*ra a*zi no'zai-goi.", "Tua*r nassa toyar."],
                 "Bangla": ["আমি ঘটনাটা দেখিনি।", "আমার একটু পানি দরকার।", "আমি ওকে চিনি না।", "আমার একজন দোভাষী দরকার।"],
                 "English": ["I don't know what actually happened.", "Where is Melissa?", "I need an interpreter."]}[self.source.get()]
        self.set_text(items[self.sample_index % len(items)])
        self.sample_index += 1

    def browse(self):
        window = tk.Toplevel(self.root)
        window.title("Search 5,000 English and Rohingya phrases")
        window.geometry("760x480")
        window.transient(self.root)
        window.grab_set()
        query = tk.StringVar()
        search = ttk.Entry(window, textvariable=query, font=("Segoe UI", 12))
        search.pack(fill="x", padx=12, pady=12)
        search.focus_set()
        listing = ttk.Treeview(window, columns=("en","rhg"), show="headings", selectmode="browse")
        listing.heading("en", text="English reference")
        listing.heading("rhg", text="Rohingya")
        listing.column("en",width=320)
        listing.column("rhg",width=370)
        foot = tk.Frame(window)
        foot.pack(side="bottom", fill="x", padx=12, pady=8)
        count = tk.Label(foot)
        count.pack(side="left")
        scroll = ttk.Scrollbar(window, command=listing.yview)
        scroll.pack(side="right", fill="y")
        listing.configure(yscrollcommand=scroll.set)
        listing.pack(fill="both", expand=True, padx=(12,0))
        def refresh(*_):
            listing.delete(*listing.get_children())
            key = query.get().casefold().strip()
            matches = 0
            for source, targets in self.bank.index.items():
                for en in targets:
                    if key in en.casefold() or key in source.casefold():
                        if matches < 200:
                            listing.insert("", "end", values=(en, source))
                        matches += 1
            count.configure(text=f"Showing {min(200,matches)} of {matches} matches")
        def select(*_):
            if listing.selection():
                self.set_text(listing.item(listing.selection()[0], "values")[1])
                window.destroy()
        ttk.Button(foot, text="Use selected phrase", command=select).pack(side="right")
        listing.bind("<Double-1>", select)
        listing.bind("<Return>", select)
        query.trace_add("write", refresh)
        refresh()

    def lock(self, busy):
        self.busy = busy
        state = "disabled" if busy else "normal"
        for w in (self.action, self.entry, self.mscheck, self.example):
            w.configure(state=state)
        self.choose.configure(state="disabled" if busy else "readonly")
        self.find.configure(state=state if self.source.get()=="Rohingya" else "disabled")

    def submit(self, *_):
        if self.busy:
            return
        source, text, want = self.source.get(), self.entry.get("1.0","end-1c"), self.malay.get()
        self.lock(True)
        self.show(status="Checking locally…")
        def run():
            start = time.perf_counter()
            try:
                r = interpret(source, text, self.bank, self.engine, want)
                route = f"CLEAR Global · row {r['line']}" if r["line"] else "Machine draft"
                if not r["english"]:
                    self.messages.put(("", "", r["warning"]))
                else:
                    self.messages.put((r["english"], r["malay"] if want else "Malay disabled",
                        f"{route}  ·  {time.perf_counter()-start:.2f} s   {r['warning']}"))
            except Exception as exc:
                self.messages.put(("", "", str(exc)))
        threading.Thread(target=run, daemon=True).start()

    def poll(self):
        try:
            self.show(*self.messages.get_nowait())
            self.lock(False)
        except queue.Empty:
            pass
        self.root.after(100, self.poll)

    def close(self):
        self.engine.close()
        self.root.destroy()


if __name__ == "__main__":
    if hasattr(ctypes, "windll"):
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    app = Tester(tk.Tk())
    try:
        app.root.mainloop()
    finally:
        app.engine.close()
