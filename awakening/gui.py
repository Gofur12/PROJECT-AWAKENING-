"""Desktop interface for PROJECT AWAKENING (Tkinter; standard library only)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .core import AwakeningCore
from .agent import SafeAgent
from .conversation import LocalAssistant
from .learning import OnlineLearner
from .vision import image_info, analyze_with_local_vision
from .voice import VoiceOutput


BG = "#0b1020"
PANEL = "#131b2e"
PANEL_ALT = "#1a2540"
TEXT = "#e8eefc"
MUTED = "#93a4c3"
ACCENT = "#7c9cff"
GREEN = "#61d6a5"


class AwakeningDesktop:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("PROJECT AWAKENING")
        self.root.geometry("1120x740")
        self.root.minsize(900, 620)
        app_data = Path(os.environ.get("APPDATA", str(Path.home()))) / "PROJECT-AWAKENING"\n        os.environ.setdefault("AWAKENING_HOME", str(app_data))\n        self.core = AwakeningCore()
        self.assistant = LocalAssistant()
        self.learner = OnlineLearner(str(app_data / "learning.json"))
        self.voice = VoiceOutput()
        self.agent = SafeAgent(self.core)
        self._style()
        self._build()
        self.refresh()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _style(self) -> None:
        self.root.configure(bg=BG)
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", font=("Segoe UI", 10))
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("PanelAlt.TFrame", background=PANEL_ALT)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("Muted.TLabel", background=BG, foreground=MUTED)
        style.configure("Panel.TLabel", background=PANEL, foreground=TEXT)
        style.configure("PanelMuted.TLabel", background=PANEL, foreground=MUTED)
        style.configure("Heading.TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 21, "bold"))
        style.configure("Metric.TLabel", background=PANEL, foreground=TEXT, font=("Segoe UI", 25, "bold"))
        style.configure("Accent.TButton", background=ACCENT, foreground="#081020", padding=(14, 9), borderwidth=0)
        style.map("Accent.TButton", background=[("active", "#9ab2ff")])
        style.configure("TButton", padding=(10, 7))
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT, rowheight=30, borderwidth=0)
        style.configure("Treeview.Heading", background=PANEL_ALT, foreground=TEXT, relief="flat")
        style.map("Treeview", background=[("selected", "#30436b")], foreground=[("selected", "#ffffff")])
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL_ALT, foreground=MUTED, padding=(14, 9))
        style.map("TNotebook.Tab", background=[("selected", PANEL)], foreground=[("selected", TEXT)])

    def _build(self) -> None:
        header = ttk.Frame(self.root, padding=(24, 18, 24, 12))
        header.pack(fill="x")
        ttk.Label(header, text="PROJECT AWAKENING", style="Heading.TLabel").pack(side="left")
        ttk.Button(header, text="Open Advanced Lab", command=self.open_advanced_lab).pack(side="right", padx=12)
        ttk.Label(header, text="EXPERIMENTAL COGNITIVE SYSTEM  •  DESKTOP", style="Muted.TLabel").pack(side="right", pady=(9, 0))

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=22, pady=(0, 14))
        self.dashboard = ttk.Frame(self.tabs, padding=18)
        self.observe_tab = ttk.Frame(self.tabs, padding=18)
        self.memory_tab = ttk.Frame(self.tabs, padding=18)
        self.self_tab = ttk.Frame(self.tabs, padding=18)
        self.tabs.add(self.dashboard, text="  Overview  ")
        self.tabs.add(self.observe_tab, text="  Perception  ")
        self.tabs.add(self.memory_tab, text="  Memory  ")
        self.tabs.add(self.self_tab, text="  Self Model  ")
        self._build_dashboard()
        self._build_observe()
        self._build_memory()
        self._build_self()
        footer = ttk.Frame(self.root, padding=(24, 4, 24, 12))
        footer.pack(fill="x")
        ttk.Label(footer, text="Research prototype • Operational behavior is not proof of subjective consciousness", style="Muted.TLabel").pack(side="left")
        ttk.Label(footer, text="LOCAL MODE", foreground=GREEN).pack(side="right")

    def _metric(self, parent: ttk.Frame, title: str) -> ttk.Label:
        card = ttk.Frame(parent, style="Panel.TFrame", padding=16)
        card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        ttk.Label(card, text=title.upper(), style="PanelMuted.TLabel").pack(anchor="w")
        value = ttk.Label(card, text="—", style="Metric.TLabel")
        value.pack(anchor="w", pady=(7, 0))
        return value

    def _build_dashboard(self) -> None:
        ttk.Label(self.dashboard, text="System overview", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(self.dashboard, text="A live view of attention, memory and internal monitoring.", style="Muted.TLabel").pack(anchor="w", pady=(3, 18))
        metrics = ttk.Frame(self.dashboard)
        metrics.pack(fill="x")
        self.cycle_value = self._metric(metrics, "Cognitive cycles")
        self.memory_value = self._metric(metrics, "Stored episodes")
        self.attention_value = self._metric(metrics, "Last attended")
        controls = ttk.Frame(self.dashboard)
        controls.pack(fill="x", pady=18)
        ttk.Button(controls, text="▶  Run cognitive cycle", style="Accent.TButton", command=self.run_cycle).pack(side="left")
        ttk.Button(controls, text="↻  Refresh", command=self.refresh).pack(side="left", padx=8)
        ttk.Label(self.dashboard, text="LATEST CYCLE OUTPUT", style="Muted.TLabel").pack(anchor="w", pady=(4, 7))
        self.output = tk.Text(self.dashboard, height=15, bg=PANEL, fg=TEXT, insertbackground=TEXT, relief="flat", padx=14, pady=12, wrap="word", font=("Consolas", 10))
        self.output.pack(fill="both", expand=True)
        self.output.configure(state="disabled")

    def _build_observe(self) -> None:
        ttk.Label(self.observe_tab, text="Send an observation", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(self.observe_tab, text="Add an event to the workspace. The next cycle will select salient events.", style="Muted.TLabel").pack(anchor="w", pady=(3, 20))
        form = ttk.Frame(self.observe_tab, style="Panel.TFrame", padding=18)
        form.pack(fill="x")
        ttk.Label(form, text="EVENT TYPE", style="PanelMuted.TLabel").pack(anchor="w")
        self.kind_var = tk.StringVar(value="user_input")
        ttk.Entry(form, textvariable=self.kind_var).pack(fill="x", pady=(5, 14))
        ttk.Label(form, text="CONTENT / PAYLOAD", style="PanelMuted.TLabel").pack(anchor="w")
        self.payload_text = tk.Text(form, height=7, bg="#0d1528", fg=TEXT, insertbackground=TEXT, relief="flat", padx=10, pady=8, font=("Consolas", 10))
        self.payload_text.pack(fill="x", pady=(5, 14))
        self.payload_text.insert("1.0", '{"message": "Hello, Awakening"}')
        row = ttk.Frame(form, style="Panel.TFrame")
        row.pack(fill="x")
        ttk.Label(row, text="SALIENCE", style="PanelMuted.TLabel").pack(side="left")
        self.salience_var = tk.DoubleVar(value=0.7)
        ttk.Scale(row, from_=0.0, to=1.0, variable=self.salience_var, orient="horizontal").pack(side="left", fill="x", expand=True, padx=12)
        self.salience_label = ttk.Label(row, text="0.70", style="Panel.TLabel")
        self.salience_label.pack(side="right")
        self.salience_var.trace_add("write", lambda *_: self.salience_label.configure(text=f"{self.salience_var.get():.2f}"))
        ttk.Button(form, text="＋  Publish observation", style="Accent.TButton", command=self.publish).pack(anchor="e", pady=(16, 0))
        ttk.Label(self.observe_tab, text="Tip: publish several observations with different salience values, then run a cognitive cycle from Overview.", style="Muted.TLabel", wraplength=850).pack(anchor="w", pady=18)

    def _build_memory(self) -> None:
        top = ttk.Frame(self.memory_tab)
        top.pack(fill="x")
        ttk.Label(top, text="Episodic memory", style="Heading.TLabel").pack(side="left")
        ttk.Button(top, text="↻  Reload", command=self.refresh_memory).pack(side="right")
        ttk.Label(self.memory_tab, text="Persistent local records stored in SQLite.", style="Muted.TLabel").pack(anchor="w", pady=(3, 14))
        columns = ("kind", "payload")
        self.memory_tree = ttk.Treeview(self.memory_tab, columns=columns, show="headings")
        self.memory_tree.heading("kind", text="EVENT TYPE")
        self.memory_tree.heading("payload", text="RECORDED CONTENT")
        self.memory_tree.column("kind", width=180, stretch=False)
        self.memory_tree.column("payload", width=700)
        self.memory_tree.pack(fill="both", expand=True)
        self.memory_tree.bind("<<TreeviewSelect>>", self.show_memory_detail)
        self.memory_detail = tk.Text(self.memory_tab, height=5, bg=PANEL, fg=TEXT, relief="flat", padx=12, pady=8, font=("Consolas", 9), wrap="word")
        self.memory_detail.pack(fill="x", pady=(10, 0))

    def _build_self(self) -> None:
        ttk.Label(self.self_tab, text="Operational self model", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(self.self_tab, text="Inspectable system state — not a claim of inner experience.", style="Muted.TLabel").pack(anchor="w", pady=(3, 14))
        self.self_text = tk.Text(self.self_tab, bg=PANEL, fg=TEXT, relief="flat", padx=16, pady=14, font=("Consolas", 10), wrap="word")
        self.self_text.pack(fill="both", expand=True)


    def open_advanced_lab(self) -> None:
        win = tk.Toplevel(self.root)
        win.title("AWAKENING — Advanced Lab")
        win.geometry("900x650")
        tabs = ttk.Notebook(win); tabs.pack(fill="both", expand=True, padx=12, pady=12)

        chat = ttk.Frame(tabs, padding=12); tabs.add(chat, text="Local AI Chat")
        ttk.Label(chat, text="Ollama local only — install Ollama and pull a model first.").pack(anchor="w")
        model = tk.StringVar(value=self.assistant.model)
        ttk.Entry(chat, textvariable=model).pack(fill="x", pady=5)
        output = tk.Text(chat, bg=PANEL, fg=TEXT, wrap="word"); output.pack(fill="both", expand=True, pady=6)
        prompt = ttk.Entry(chat); prompt.pack(fill="x")
        def send():
            msg=prompt.get().strip()
            if not msg: return
            prompt.delete(0,"end"); output.insert("end","YOU: "+msg+"\n")
            self.assistant.model=model.get().strip()
            try:
                answer=self.assistant.chat(msg); output.insert("end","AWAKENING: "+answer+"\n\n")
                self.last_answer=answer
            except Exception as exc: output.insert("end","ERROR: "+str(exc)+"\n")
        row=ttk.Frame(chat); row.pack(fill="x")
        ttk.Button(row,text="Send",command=send).pack(side="left")
        ttk.Button(row,text="Speak last answer",command=lambda: self._speak_last()).pack(side="left",padx=8)

        vision=ttk.Frame(tabs,padding=12); tabs.add(vision,text="Vision")
        path=tk.StringVar()
        ttk.Entry(vision,textvariable=path).pack(fill="x")
        result=tk.Text(vision,bg=PANEL,fg=TEXT,wrap="word"); result.pack(fill="both",expand=True,pady=8)
        def browse():
            p=filedialog.askopenfilename(filetypes=[("Images","*.png *.jpg *.jpeg *.webp *.bmp")])
            if p: path.set(p)
        def inspect():
            try: result.insert("end",json.dumps(image_info(path.get()),indent=2)+"\n")
            except Exception as exc: messagebox.showerror("Vision",str(exc))
        def analyze():
            try:
                text=analyze_with_local_vision(path.get()); result.insert("end","LOCAL MODEL: "+text+"\n")
                self.core.observe("image_analysis",{"description":text},0.9)
            except Exception as exc: messagebox.showerror("Vision model",str(exc))
        row=ttk.Frame(vision); row.pack(fill="x")
        ttk.Button(row,text="Browse",command=browse).pack(side="left")
        ttk.Button(row,text="Inspect metadata",command=inspect).pack(side="left",padx=6)
        ttk.Button(row,text="Analyze with local vision model",command=analyze).pack(side="left")

        learning=ttk.Frame(tabs,padding=12); tabs.add(learning,text="Learning")
        ttk.Label(learning,text="Train a small online classifier using labeled numeric examples.").pack(anchor="w")
        features=ttk.Entry(learning); features.insert(0,'{"curiosity":0.8,"urgency":0.2}'); features.pack(fill="x",pady=5)
        label=ttk.Entry(learning); label.insert(0,"explore"); label.pack(fill="x",pady=5)
        status=ttk.Label(learning,text=""); status.pack(anchor="w",pady=8)
        def train():
            try:
                values=json.loads(features.get())
                if not isinstance(values,dict) or not all(isinstance(v,(int,float)) for v in values.values()): raise ValueError("Features must be numeric JSON.")
                self.learner.learn(values,label.get().strip())
                status.configure(text=json.dumps(self.learner.snapshot()))
            except Exception as exc: messagebox.showerror("Learning",str(exc))
        ttk.Button(learning,text="Train example",command=train).pack(anchor="w")
        status.configure(text=json.dumps(self.learner.snapshot()))

        agent=ttk.Frame(tabs,padding=12); tabs.add(agent,text="Safe Agent")
        ttk.Label(agent,text="Only local allowlisted actions; manual approval is required.").pack(anchor="w")
        operation=tk.StringVar(value="remember_note")
        ttk.Combobox(agent,textvariable=operation,state="readonly",values=list(SafeAgent.ALLOWED)).pack(fill="x",pady=5)
        description=ttk.Entry(agent); description.insert(0,"Save a note"); description.pack(fill="x",pady=5)
        log=tk.Text(agent,bg=PANEL,fg=TEXT); log.pack(fill="both",expand=True,pady=8)
        def propose():
            try:
                action=self.agent.propose(description.get(),operation.get())
                log.insert("end","PENDING: "+action.description+" — click Approve to execute\n")
            except Exception as exc: messagebox.showerror("Agent",str(exc))
        def approve():
            for i,a in enumerate(self.agent.pending):
                if not a.approved:
                    try: log.insert("end","RESULT: "+self.agent.approve(i)+"\n"); self.refresh()
                    except Exception as exc: messagebox.showerror("Agent",str(exc))
                    return
            messagebox.showinfo("Agent","No pending action.")
        row=ttk.Frame(agent); row.pack(fill="x")
        ttk.Button(row,text="Propose",command=propose).pack(side="left")
        ttk.Button(row,text="Approve pending action",command=approve).pack(side="left",padx=8)

    def _speak_last(self) -> None:
        try: self.voice.speak(getattr(self,"last_answer","No answer yet."))
        except Exception as exc: messagebox.showwarning("Voice unavailable",str(exc))

    def publish(self) -> None:
        kind = self.kind_var.get().strip()
        if not kind:
            messagebox.showwarning("Missing event type", "Enter an event type first.")
            return
        try:
            payload = json.loads(self.payload_text.get("1.0", "end").strip() or "{}")
            if not isinstance(payload, dict):
                raise ValueError("Payload must be a JSON object.")
        except (json.JSONDecodeError, ValueError) as exc:
            messagebox.showerror("Invalid payload", str(exc))
            return
        self.core.observe(kind, payload, max(0.0, min(1.0, self.salience_var.get())))
        messagebox.showinfo("Observation published", f"Event '{kind}' added to the workspace.")
        self.tabs.select(self.dashboard)

    def run_cycle(self) -> None:
        try:
            result = self.core.step()
            rendered = json.dumps({
                "cycle": result.cycle,
                "attended_events": result.workspace,
                "memory_size": result.memory_size,
                "self_state": result.self_state,
                "metacognition": result.metacognition,
                "prediction_errors": result.prediction_errors[-5:],
            }, indent=2, ensure_ascii=False)
            self.output.configure(state="normal")
            self.output.delete("1.0", "end")
            self.output.insert("1.0", rendered)
            self.output.configure(state="disabled")
            self.refresh()
        except Exception as exc:
            messagebox.showerror("Cognitive cycle failed", str(exc))

    def refresh(self) -> None:
        state = self.core.self_model.snapshot()
        self.cycle_value.configure(text=str(self.core.cycle))
        self.memory_value.configure(text=str(len(self.core.memory)))
        self.attention_value.configure(text=str(state.get("attended_count", 0)))
        self.self_text.configure(state="normal")
        self.self_text.delete("1.0", "end")
        self.self_text.insert("1.0", json.dumps(state, indent=2, ensure_ascii=False))
        self.self_text.configure(state="disabled")
        self.refresh_memory()

    def refresh_memory(self) -> None:
        for item in self.memory_tree.get_children():
            self.memory_tree.delete(item)
        for index, episode in enumerate(self.core.memory.recent(100)):
            kind = str(episode.get("kind", "unknown"))
            payload = {key: value for key, value in episode.items() if key != "kind"}
            self.memory_tree.insert("", "end", iid=str(index), values=(kind, json.dumps(payload, ensure_ascii=False)))
        self.memory_detail.configure(state="normal")
        self.memory_detail.delete("1.0", "end")
        self.memory_detail.insert("1.0", "Select a memory record to inspect its complete payload.")
        self.memory_detail.configure(state="disabled")

    def show_memory_detail(self, _event=None) -> None:
        selected = self.memory_tree.selection()
        if not selected:
            return
        episodes = self.core.memory.recent(100)
        index = int(selected[0])
        if index < len(episodes):
            self.memory_detail.configure(state="normal")
            self.memory_detail.delete("1.0", "end")
            self.memory_detail.insert("1.0", json.dumps(episodes[index], indent=2, ensure_ascii=False))
            self.memory_detail.configure(state="disabled")

    def close(self) -> None:
        self.core.memory.close()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    AwakeningDesktop(root)
    root.mainloop()


if __name__ == "__main__":
    main()
