
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import queue
import json

from datetime import datetime

from core.brain import KZBrain
from core.planner import KZPlanner
from core.executor import KZExecutor
from core.task_engine import KZTaskEngine


class KZAgentApp:

    def __init__(self, root):

        self.root = root

        self.root.title("KZ_AGENT")
        self.root.geometry("1150x760")
        self.root.minsize(850, 600)
        self.root.configure(bg="#F4F6FA")

        self.brain = KZBrain()
        self.planner = KZPlanner()
        self.executor = KZExecutor()

        self.task_engine = KZTaskEngine(
            executor=self.executor
        )

        self.events = queue.Queue()

        self.busy = False
        self.task_paused = False
        self.close_when_idle = False

        self.pending_plan = None
        self.current_task = None
        self.approval_window = None

        self.ai_mode = "hybrid"

        self.setup_style()
        self.build_ui()

        self.root.after(100, self.process_events)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    # ======================================
    # STYLE
    # ======================================

    def setup_style(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TButton",
            font=("Segoe UI", 10),
            padding=8
        )

        style.configure(
            "KZ.Horizontal.TProgressbar",
            troughcolor="#E2E8F0",
            background="#1769D2",
            bordercolor="#E2E8F0",
            lightcolor="#1769D2",
            darkcolor="#1769D2"
        )

    # ======================================
    # MAIN UI
    # ======================================

    def build_ui(self):

        header = tk.Frame(
            self.root,
            bg="#FFFFFF",
            height=75
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        logo = tk.Label(
            header,
            text="KZ",
            bg="#1769D2",
            fg="white",
            font=("Segoe UI", 19, "bold"),
            width=4
        )

        logo.pack(
            side="left",
            padx=(20, 12),
            pady=12
        )

        title_frame = tk.Frame(
            header,
            bg="white"
        )

        title_frame.pack(
            side="left",
            pady=10
        )

        tk.Label(
            title_frame,
            text="KZ_AGENT",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg="#172B4D"
        ).pack(anchor="w")

        tk.Label(
            title_frame,
            text="AI Computer Assistant · v0.3",
            font=("Segoe UI", 9),
            bg="white",
            fg="#8492A6"
        ).pack(anchor="w")

        self.status_label = tk.Label(
            header,
            text="● READY",
            font=("Segoe UI", 10, "bold"),
            fg="#16834A",
            bg="white"
        )

        self.status_label.pack(
            side="right",
            padx=20
        )

        body = tk.Frame(
            self.root,
            bg="#F4F6FA"
        )

        body.pack(
            fill="both",
            expand=True,
            padx=16,
            pady=16
        )

        self.build_sidebar(body)
        self.build_chat_area(body)

    # ======================================
    # SIDEBAR
    # ======================================

    def build_sidebar(self, parent):

        sidebar = tk.Frame(
            parent,
            bg="#FFFFFF",
            width=230
        )

        sidebar.pack(
            side="left",
            fill="y",
            padx=(0, 14)
        )

        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="WORKSPACE",
            font=("Segoe UI", 9, "bold"),
            fg="#94A3B8",
            bg="white"
        ).pack(
            anchor="w",
            padx=18,
            pady=(22, 15)
        )

        self.sidebar_button(
            sidebar,
            "＋  New conversation",
            self.new_conversation,
            "#EAF2FF",
            "#1769D2"
        )

        self.sidebar_button(
            sidebar,
            "⚙  Settings",
            self.open_settings
        )

        self.sidebar_button(
            sidebar,
            "📋  Task history",
            self.show_history
        )

        tk.Frame(
            sidebar,
            bg="#E8EDF4",
            height=1
        ).pack(
            fill="x",
            padx=16,
            pady=20
        )

        tk.Label(
            sidebar,
            text="CURRENT SESSION",
            font=("Segoe UI", 9, "bold"),
            fg="#94A3B8",
            bg="white"
        ).pack(
            anchor="w",
            padx=18,
            pady=(0, 12)
        )

        self.session_label = tk.Label(
            sidebar,
            text="New conversation",
            bg="white",
            fg="#475569",
            font=("Segoe UI", 10),
            wraplength=190,
            justify="left"
        )

        self.session_label.pack(
            anchor="w",
            padx=18
        )

    def sidebar_button(
        self,
        parent,
        text,
        command,
        background="#FFFFFF",
        foreground="#475569"
    ):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=background,
            fg=foreground,
            activebackground="#EAF2FF",
            activeforeground="#1769D2",
            relief="flat",
            anchor="w",
            font=("Segoe UI", 10),
            padx=15,
            pady=12,
            cursor="hand2"
        )

        button.pack(
            fill="x",
            padx=10,
            pady=3
        )

    # ======================================
    # CHAT AREA
    # ======================================

    def build_chat_area(self, parent):

        chat_area = tk.Frame(
            parent,
            bg="#F4F6FA"
        )

        chat_area.pack(
            side="left",
            fill="both",
            expand=True
        )

        chat_header = tk.Frame(
            chat_area,
            bg="#FFFFFF",
            height=55
        )

        chat_header.pack(fill="x")
        chat_header.pack_propagate(False)

        tk.Label(
            chat_header,
            text="Assistant",
            bg="white",
            fg="#172B4D",
            font=("Segoe UI", 12, "bold")
        ).pack(
            side="left",
            padx=18,
            pady=14
        )

        self.mode_label = tk.Label(
            chat_header,
            text="HYBRID AI",
            bg="#EAF2FF",
            fg="#1769D2",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=5
        )

        self.mode_label.pack(
            side="right",
            padx=15
        )

        # TASK PROGRESS

        progress_frame = tk.Frame(
            chat_area,
            bg="white",
            padx=15,
            pady=10
        )

        progress_frame.pack(
            fill="x",
            pady=(8, 0)
        )

        self.progress_label = tk.Label(
            progress_frame,
            text="Görev bekleniyor",
            bg="white",
            fg="#64748B",
            font=("Segoe UI", 9)
        )

        self.progress_label.pack(
            anchor="w"
        )

        self.progress_bar = ttk.Progressbar(
            progress_frame,
            style="KZ.Horizontal.TProgressbar",
            maximum=100,
            value=0
        )

        self.progress_bar.pack(
            fill="x",
            pady=(7, 5)
        )

        control_frame = tk.Frame(
            progress_frame,
            bg="white"
        )

        control_frame.pack(
            fill="x"
        )

        self.pause_button = tk.Button(
            control_frame,
            text="Duraklat",
            command=self.pause_task,
            bg="#FFF4D6",
            fg="#92400E",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=5,
            state="disabled"
        )

        self.pause_button.pack(
            side="left"
        )

        self.resume_button = tk.Button(
            control_frame,
            text="Devam ettir",
            command=self.resume_task,
            bg="#EAF2FF",
            fg="#1769D2",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=5,
            state="disabled"
        )

        self.resume_button.pack(
            side="left",
            padx=(8, 0)
        )

        # INPUT

        input_frame = tk.Frame(
            chat_area,
            bg="#FFFFFF",
            padx=12,
            pady=12
        )

        input_frame.pack(
            side="bottom",
            fill="x"
        )

        self.input_box = tk.Text(
            input_frame,
            height=3,
            font=("Segoe UI", 11),
            bg="#F8FAFC",
            fg="#263449",
            relief="flat",
            wrap="word",
            padx=12,
            pady=10
        )

        self.input_box.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        self.input_box.bind(
            "<Return>",
            self.enter_pressed
        )

        self.send_button = tk.Button(
            input_frame,
            text="Send  ➤",
            command=self.send_message,
            bg="#1769D2",
            fg="white",
            activebackground="#1255AB",
            activeforeground="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            cursor="hand2"
        )

        self.send_button.pack(
            side="right",
            fill="y"
        )

        tk.Label(
            chat_area,
            text="KZ_AGENT · Ready to assist",
            bg="#F4F6FA",
            fg="#94A3B8",
            font=("Segoe UI", 8)
        ).pack(
            side="bottom",
            pady=(5, 0)
        )

        # CHAT HISTORY

        chat_box = tk.Frame(
            chat_area,
            bg="#F4F6FA"
        )

        chat_box.pack(
            side="top",
            fill="both",
            expand=True,
            pady=12
        )

        self.chat = tk.Text(
            chat_box,
            bg="#FFFFFF",
            fg="#263449",
            font=("Segoe UI", 11),
            wrap="word",
            relief="flat",
            padx=20,
            pady=20,
            state="disabled",
            spacing1=5,
            spacing3=12
        )

        scrollbar = ttk.Scrollbar(
            chat_box,
            command=self.chat.yview
        )

        self.chat.configure(
            yscrollcommand=scrollbar.set
        )

        self.chat.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.chat.tag_configure(
            "user",
            foreground="#1769D2",
            font=("Segoe UI", 10, "bold")
        )

        self.chat.tag_configure(
            "assistant",
            foreground="#172B4D",
            font=("Segoe UI", 10, "bold")
        )

        self.chat.tag_configure(
            "message",
            foreground="#475569",
            lmargin1=10,
            lmargin2=10
        )

        self.chat.tag_configure(
            "success",
            foreground="#16834A",
            font=("Segoe UI", 10, "bold")
        )

        self.chat.tag_configure(
            "error",
            foreground="#DC2626",
            font=("Segoe UI", 10, "bold")
        )

        self.add_message(
            "assistant",
            "Merhaba! Ben KZ_AGENT. Görevini yaz, önce bir plan hazırlayayım."
        )

    # ======================================
    # CHAT MESSAGES
    # ======================================

    def add_message(self, sender, message, tag=None):

        self.chat.configure(state="normal")

        timestamp = datetime.now().strftime("%H:%M")

        name = "You" if sender == "user" else "KZ_AGENT"

        self.chat.insert(
            "end",
            f"{name}  ·  {timestamp}\n",
            tag or sender
        )

        self.chat.insert(
            "end",
            str(message) + "\n\n",
            "message"
        )

        self.chat.configure(state="disabled")
        self.chat.see("end")

    def enter_pressed(self, event):

        if event.state & 0x0001:
            return None

        self.send_message()
        return "break"

    # ======================================
    # SEND TASK
    # ======================================

    def send_message(self):

        if self.busy or self.task_paused:
            return

        task = self.input_box.get(
            "1.0",
            "end"
        ).strip()

        if not task:
            return

        self.input_box.delete(
            "1.0",
            "end"
        )

        self.add_message("user", task)

        self.session_label.configure(
            text=task[:35] + ("..." if len(task) > 35 else "")
        )

        self.busy = True

        self.send_button.configure(
            state="disabled",
            text="Planning..."
        )

        self.status_label.configure(
            text="● PLANNING",
            fg="#D97706"
        )

        self.progress_label.configure(
            text="Görev planı hazırlanıyor..."
        )

        self.add_message(
            "assistant",
            "Görev planı hazırlanıyor..."
        )

        threading.Thread(
            target=self.create_plan_worker,
            args=(task,),
            daemon=True
        ).start()

    # ======================================
    # PLAN WORKER
    # ======================================

    def create_plan_worker(self, task):

        try:

            plan = self.planner.create_plan(task)

            if not isinstance(plan, dict):
                raise ValueError("Geçersiz görev planı.")

            if "error" in plan:
                raise ValueError(plan["error"])

            steps = plan.get("steps", [])

            if not steps:
                raise ValueError(
                    "Uygulanabilir görev bulunamadı."
                )

            self.events.put(
                ("plan_ready", plan)
            )

        except Exception as error:

            self.events.put(
                ("error", str(error))
            )

    # ======================================
    # PLAN APPROVAL
    # ======================================

    def show_plan(self, plan):

        if not self.busy:
            return

        self.pending_plan = plan

        window = tk.Toplevel(self.root)

        window.title("KZ_AGENT - Plan Approval")
        window.geometry("700x560")
        window.minsize(500, 400)
        window.configure(bg="#F4F6FA")
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="Görev Planı",
            font=("Segoe UI", 18, "bold"),
            bg="#F4F6FA",
            fg="#172B4D"
        ).pack(
            anchor="w",
            padx=22,
            pady=(20, 5)
        )

        tk.Label(
            window,
            text=plan.get("goal", "Görev"),
            font=("Segoe UI", 10),
            bg="#F4F6FA",
            fg="#64748B",
            wraplength=640,
            justify="left"
        ).pack(
            anchor="w",
            padx=22,
            pady=(0, 15)
        )

        container = tk.Frame(
            window,
            bg="white"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 15)
        )

        text = tk.Text(
            container,
            wrap="word",
            font=("Consolas", 10),
            bg="white",
            fg="#334155",
            relief="flat",
            padx=15,
            pady=15
        )

        scrollbar = ttk.Scrollbar(
            container,
            command=text.yview
        )

        text.configure(
            yscrollcommand=scrollbar.set
        )

        text.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        for index, step in enumerate(
            plan["steps"],
            start=1
        ):

            text.insert(
                "end",
                f"{index}. {step.get('action', 'Bilinmeyen işlem')}\n"
            )

            parameters = step.get("parameters", {})

            for key, value in parameters.items():

                if isinstance(value, (dict, list)):
                    display_value = json.dumps(
                        value,
                        ensure_ascii=False,
                        indent=2
                    )
                else:
                    display_value = str(value)

                text.insert(
                    "end",
                    f"   {key}:\n{display_value}\n"
                )

            text.insert(
                "end",
                "\n" + ("-" * 45) + "\n\n"
            )

        text.configure(state="disabled")

        buttons = tk.Frame(
            window,
            bg="#F4F6FA"
        )

        buttons.pack(
            fill="x",
            padx=20,
            pady=(0, 18)
        )

        tk.Button(
            buttons,
            text="Reddet",
            command=lambda: self.reject_plan(window),
            bg="#E2E8F0",
            fg="#334155",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=22,
            pady=10
        ).pack(side="left")

        tk.Button(
            buttons,
            text="Onayla ve Uygula",
            command=lambda: self.approve_plan(window),
            bg="#1769D2",
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=22,
            pady=10
        ).pack(side="right")

        window.protocol(
            "WM_DELETE_WINDOW",
            lambda: self.reject_plan(window)
        )

        self.approval_window = window

    # ======================================
    # APPROVE PLAN
    # ======================================

    def approve_plan(self, window):

        if self.pending_plan is None:
            return

        plan = self.pending_plan

        try:

            self.current_task = self.task_engine.prepare_task(
                plan
            )

            self.task_engine.approve_task()

        except Exception as error:

            messagebox.showerror(
                "KZ_AGENT",
                f"Görev onaylanamadı:\n{error}",
                parent=window
            )

            return

        self.pending_plan = None

        try:
            window.grab_release()
            window.destroy()
        except tk.TclError:
            pass

        self.approval_window = None

        self.add_message(
            "assistant",
            "Plan onaylandı. KZ Task Engine çalışmaya başlıyor."
        )

        self.status_label.configure(
            text="● EXECUTING",
            fg="#D97706"
        )

        self.progress_label.configure(
            text="Görev başlatılıyor..."
        )

        self.pause_button.configure(
            state="normal"
        )

        self.resume_button.configure(
            state="disabled"
        )

        self.send_button.configure(
            text="Working..."
        )

        threading.Thread(
            target=self.execute_task_worker,
            daemon=True
        ).start()

    def reject_plan(self, window):

        self.pending_plan = None

        try:
            window.grab_release()
            window.destroy()
        except tk.TclError:
            pass

        self.approval_window = None

        self.add_message(
            "assistant",
            "Plan reddedildi. Hiçbir işlem gerçekleştirilmedi."
        )

        self.finish_task()

    # ======================================
    # TASK EXECUTION
    # ======================================

    def progress_callback(self, event):

        # Bu fonksiyon worker thread tarafından çağrılır.
        # Tkinter arayüzüne doğrudan dokunmaz.

        self.events.put(
            ("engine_progress", event)
        )

    def execute_task_worker(self):

        try:

            self.task_engine.run_task(
                progress_callback=self.progress_callback
            )

            status = self.task_engine.get_status()

            self.events.put(
                ("engine_finished", status)
            )

        except Exception as error:

            self.events.put(
                ("error", str(error))
            )

    # ======================================
    # PAUSE TASK
    # ======================================

    def pause_task(self):

        if not self.busy:
            return

        try:

            self.task_engine.request_stop()

            self.pause_button.configure(
                state="disabled"
            )

            self.progress_label.configure(
                text="Duraklatma bekleniyor. Mevcut adım tamamlanacak..."
            )

            self.status_label.configure(
                text="● PAUSING",
                fg="#D97706"
            )

            self.add_message(
                "assistant",
                "Duraklatma isteği gönderildi. Mevcut adım tamamlandığında görev duraklatılacak."
            )

        except Exception as error:

            self.add_message(
                "assistant",
                f"Duraklatma isteği gönderilemedi: {error}",
                "error"
            )

    # ======================================
    # RESUME TASK
    # ======================================

    def resume_task(self):

        if not self.task_paused:
            return

        self.task_paused = False
        self.busy = True

        self.send_button.configure(
            state="disabled",
            text="Working..."
        )

        self.resume_button.configure(
            state="disabled"
        )

        self.pause_button.configure(
            state="normal"
        )

        self.status_label.configure(
            text="● EXECUTING",
            fg="#D97706"
        )

        self.progress_label.configure(
            text="Göreve devam ediliyor..."
        )

        self.add_message(
            "assistant",
            "Göreve kaldığı yerden devam ediliyor."
        )

        threading.Thread(
            target=self.resume_task_worker,
            daemon=True
        ).start()

    def resume_task_worker(self):

        try:

            self.task_engine.resume_task(
                progress_callback=self.progress_callback
            )

            status = self.task_engine.get_status()

            self.events.put(
                ("engine_finished", status)
            )

        except Exception as error:

            self.events.put(
                ("error", str(error))
            )

    # ======================================
    # EVENT PROCESSING
    # ======================================

    def process_events(self):

        try:

            while True:

                event, data = self.events.get_nowait()

                if event == "plan_ready":

                    self.add_message(
                        "assistant",
                        f"{len(data['steps'])} işlem içeren plan hazırlandı. Onayını bekliyorum."
                    )

                    self.show_plan(data)

                elif event == "engine_progress":

                    self.handle_engine_progress(data)

                elif event == "engine_finished":

                    self.handle_task_finished(data)

                elif event == "error":

                    self.add_message(
                        "assistant",
                        f"Görev gerçekleştirilemedi: {data}",
                        "error"
                    )

                    self.finish_task()

                elif event == "close_ready":

                    self.root.destroy()
                    return

        except queue.Empty:
            pass

        if self.root.winfo_exists():
            self.root.after(
                100,
                self.process_events
            )

    # ======================================
    # PROGRESS DISPLAY
    # ======================================

    def handle_engine_progress(self, event):

        if not isinstance(event, dict):
            return

        message = event.get(
            "message",
            "Görev yürütülüyor..."
        )

        percentage = event.get(
            "percentage",
            None
        )

        current = event.get(
            "current_step",
            None
        )

        total = event.get(
            "total",
            None
        )

        if percentage is not None:

            try:
                percentage = max(
                    0,
                    min(100, float(percentage))
                )

                self.progress_bar.configure(
                    value=percentage
                )

            except (ValueError, TypeError):
                pass

        if current is not None and total is not None:

            self.progress_label.configure(
                text=f"{message}  ({current}/{total})"
            )

        else:

            self.progress_label.configure(
                text=str(message)
            )

        event_name = event.get("event", "")

        if event_name == "step_started":

            self.status_label.configure(
                text="● EXECUTING",
                fg="#D97706"
            )

        elif event_name == "step_completed":

            self.status_label.configure(
                text="● VERIFYING",
                fg="#1769D2"
            )

        elif event_name == "failed":

            self.status_label.configure(
                text="● ERROR",
                fg="#DC2626"
            )

    # ======================================
    # TASK FINISHED
    # ======================================

    def handle_task_finished(self, status):

        if not isinstance(status, dict):
            status = {}

        task_status = status.get(
            "status",
            "unknown"
        )

        progress = status.get(
            "progress",
            {}
        )

        completed = progress.get(
            "completed",
            0
        )

        failed = progress.get(
            "failed",
            0
        )

        total = progress.get(
            "total",
            0
        )

        percentage = progress.get(
            "percentage",
            0
        )

        self.progress_bar.configure(
            value=percentage
        )

        if task_status == "paused":

            self.busy = False
            self.task_paused = True

            self.pause_button.configure(
                state="disabled"
            )

            self.resume_button.configure(
                state="normal"
            )

            self.send_button.configure(
                state="disabled",
                text="Paused"
            )

            self.status_label.configure(
                text="● PAUSED",
                fg="#D97706"
            )

            self.progress_label.configure(
                text=f"Görev duraklatıldı: {completed}/{total} adım tamamlandı."
            )

            self.add_message(
                "assistant",
                f"Görev duraklatıldı. İlerleme: {completed}/{total}. Devam ettirmek için 'Devam ettir' düğmesine bas."
            )

            if self.close_when_idle:
                self.root.destroy()

            return

        if task_status == "completed":

            self.add_message(
                "assistant",
                f"Görev başarıyla tamamlandı! {completed}/{total} adım doğrulandı.",
                "success"
            )

        elif task_status == "failed":

            self.add_message(
                "assistant",
                f"Görev başarısız oldu. Tamamlanan: {completed}, başarısız: {failed}.",
                "error"
            )

        elif task_status == "cancelled":

            self.add_message(
                "assistant",
                "Görev iptal edildi."
            )

        else:

            self.add_message(
                "assistant",
                f"Görev sona erdi. Durum: {task_status}"
            )

        self.finish_task()

    # ======================================
    # FINISH TASK
    # ======================================

    def finish_task(self):

        self.busy = False
        self.task_paused = False
        self.pending_plan = None

        self.send_button.configure(
            state="normal",
            text="Send  ➤"
        )

        self.pause_button.configure(
            state="disabled"
        )

        self.resume_button.configure(
            state="disabled"
        )

        self.status_label.configure(
            text="● READY",
            fg="#16834A"
        )

        self.progress_label.configure(
            text="Görev bekleniyor"
        )

        if self.close_when_idle:
            self.root.destroy()

    # ======================================
    # SETTINGS
    # ======================================

    def open_settings(self):

        if self.busy:
            messagebox.showwarning(
                "KZ_AGENT",
                "Görev çalışırken ayarlar değiştirilemez."
            )
            return

        window = tk.Toplevel(self.root)

        window.title("KZ_AGENT Settings")
        window.geometry("440x430")
        window.configure(bg="#F4F6FA")
        window.transient(self.root)

        tk.Label(
            window,
            text="Settings",
            font=("Segoe UI", 19, "bold"),
            bg="#F4F6FA",
            fg="#172B4D"
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 5)
        )

        tk.Label(
            window,
            text="Configure your AI assistant.",
            bg="#F4F6FA",
            fg="#64748B"
        ).pack(
            anchor="w",
            padx=25
        )

        card = tk.Frame(
            window,
            bg="white",
            padx=20,
            pady=20
        )

        card.pack(
            fill="x",
            padx=20,
            pady=20
        )

        tk.Label(
            card,
            text="AI Mode",
            bg="white",
            fg="#172B4D",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")

        mode_var = tk.StringVar(
            value=self.ai_mode
        )

        for value, label in [
            ("local", "Local AI (Ollama)"),
            ("cloud", "Cloud AI"),
            ("hybrid", "Hybrid AI")
        ]:

            tk.Radiobutton(
                card,
                text=label,
                variable=mode_var,
                value=value,
                bg="white",
                activebackground="white",
                font=("Segoe UI", 10)
            ).pack(
                anchor="w",
                pady=5
            )

        tk.Label(
            card,
            text="Background mode: Disabled",
            bg="white",
            fg="#475569",
            font=("Segoe UI", 10)
        ).pack(
            anchor="w",
            pady=(20, 5)
        )

        tk.Label(
            card,
            text="Automatic startup: Disabled",
            bg="white",
            fg="#475569",
            font=("Segoe UI", 10)
        ).pack(anchor="w")

        tk.Button(
            window,
            text="Save Settings",
            bg="#1769D2",
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=20,
            pady=10,
            command=lambda: self.save_settings(
                mode_var.get(),
                window
            )
        ).pack(
            anchor="e",
            padx=25
        )

    def save_settings(self, mode, window):

        self.ai_mode = mode
        self.brain.mode = mode
        self.planner.brain.mode = mode

        self.mode_label.configure(
            text=f"{mode.upper()} AI"
        )

        window.destroy()

        messagebox.showinfo(
            "KZ_AGENT",
            "Settings saved!"
        )

    # ======================================
    # OTHER
    # ======================================

    def new_conversation(self):

        if self.busy or self.task_paused:
            messagebox.showwarning(
                "KZ_AGENT",
                "Aktif bir görev varken yeni sohbet başlatılamaz."
            )
            return

        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")

        self.session_label.configure(
            text="New conversation"
        )

        self.progress_bar.configure(
            value=0
        )

        self.add_message(
            "assistant",
            "Yeni sohbet başladı. Sana nasıl yardımcı olabilirim?"
        )

    def show_history(self):

        messagebox.showinfo(
            "Task History",
            "Görev geçmişi sonraki sürümde eklenecek."
        )

    # ======================================
    # CLOSE
    # ======================================

    def close(self):

        if self.busy and self.current_task is not None:

            answer = messagebox.askyesno(
                "KZ_AGENT",
                "Görev hâlâ çalışıyor. Kapatmadan önce mevcut adımın bitmesini bekleyelim mi?"
            )

            if not answer:
                return

            self.close_when_idle = True

            try:
                self.task_engine.request_stop()
            except Exception:
                pass

            self.status_label.configure(
                text="● WAITING",
                fg="#D97706"
            )

            self.progress_label.configure(
                text="Kapatmak için mevcut adımın tamamlanması bekleniyor..."
            )

            return

        if self.task_paused:

            answer = messagebox.askyesno(
                "KZ_AGENT",
                "Görev duraklatılmış durumda. Kaydedilmiş ilerlemeyle uygulamayı kapatmak istiyor musun?"
            )

            if not answer:
                return

        self.root.destroy()


def main():

    root = tk.Tk()

    app = KZAgentApp(root)

    root.mainloop()


if __name__ == "__main__":
    main()
