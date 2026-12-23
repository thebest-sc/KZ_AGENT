
import json
import threading
import uuid

from datetime import datetime, timezone
from pathlib import Path

import config


class KZTaskState:

    VALID_STATUSES = {
        "pending",
        "approved",
        "running",
        "paused",
        "completed",
        "failed",
        "cancelled"
    }

    VALID_STEP_STATUSES = {
        "pending",
        "running",
        "completed",
        "failed",
        "skipped"
    }

    def __init__(self):

        self.state_file = Path(config.TASK_STATE_FILE)
        self.lock = threading.RLock()

        self.current_task = None

    # ======================================
    # TIME
    # ======================================

    def get_time(self):

        return datetime.now(
            timezone.utc
        ).isoformat()

    # ======================================
    # SAVE
    # ======================================

    def save(self):

        with self.lock:

            if self.current_task is None:
                return False

            self.state_file.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            temporary_file = self.state_file.with_suffix(
                ".tmp"
            )

            with open(
                temporary_file,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    self.current_task,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

                file.flush()

            temporary_file.replace(self.state_file)

            return True

    # ======================================
    # LOAD
    # ======================================

    def load(self):

        with self.lock:

            if not self.state_file.exists():
                return None

            try:

                with open(
                    self.state_file,
                    "r",
                    encoding="utf-8"
                ) as file:

                    data = json.load(file)

                self.validate_state(data)

                self.current_task = data

                return self.current_task

            except Exception as error:

                print(
                    f"KZ_TASK_STATE: Kayıt yüklenemedi: {error}"
                )

                return None

    # ======================================
    # VALIDATION
    # ======================================

    def validate_state(self, state):

        if not isinstance(state, dict):
            raise ValueError("Görev kaydı geçersiz.")

        required_fields = {
            "task_id",
            "goal",
            "status",
            "steps",
            "current_step",
            "created_at",
            "updated_at"
        }

        if not required_fields.issubset(state.keys()):
            raise ValueError("Görev kaydında eksik alan var.")

        if state["status"] not in self.VALID_STATUSES:
            raise ValueError("Geçersiz görev durumu.")

        if not isinstance(state["steps"], list):
            raise ValueError("Görev adımları liste olmalı.")

        if len(state["steps"]) > config.MAX_TASK_STEPS:
            raise ValueError("Görev adımı sınırı aşılmış.")

        if not isinstance(state["current_step"], int):
            raise ValueError("Geçersiz mevcut adım.")

        if not 0 <= state["current_step"] <= len(state["steps"]):
            raise ValueError("Mevcut adım sınır dışında.")

        for step in state["steps"]:

            if not isinstance(step, dict):
                raise ValueError("Geçersiz görev adımı.")

            if step.get("status") not in self.VALID_STEP_STATUSES:
                raise ValueError("Geçersiz adım durumu.")

    # ======================================
    # CREATE TASK
    # ======================================

    def create_task(self, goal, steps):

        if not isinstance(goal, str) or not goal.strip():
            raise ValueError("Görev açıklaması boş olamaz.")

        if not isinstance(steps, list) or not steps:
            raise ValueError("Görev adımları boş olamaz.")

        if len(steps) > config.MAX_TASK_STEPS:
            raise ValueError("Maksimum görev adımı aşıldı.")

        prepared_steps = []

        for index, step in enumerate(steps, start=1):

            if not isinstance(step, dict):
                raise ValueError(
                    f"{index}. görev adımı geçersiz."
                )

            action = step.get("action")
            parameters = step.get("parameters")

            if not isinstance(action, str):
                raise ValueError(
                    f"{index}. adımın işlemi geçersiz."
                )

            if not isinstance(parameters, dict):
                raise ValueError(
                    f"{index}. adımın parametreleri geçersiz."
                )

            prepared_steps.append({
                "step_number": index,
                "action": action,
                "parameters": parameters,
                "status": "pending",
                "result": None,
                "error": None,
                "started_at": None,
                "completed_at": None
            })

        now = self.get_time()

        with self.lock:

            self.current_task = {
                "task_id": str(uuid.uuid4()),
                "goal": goal,
                "status": "pending",
                "steps": prepared_steps,
                "current_step": 0,
                "completed_steps": 0,
                "failed_steps": 0,
                "created_at": now,
                "updated_at": now,
                "started_at": None,
                "completed_at": None,
                "last_error": None
            }

            self.save()

            return self.current_task

    # ======================================
    # GET TASK
    # ======================================

    def get_task(self):

        with self.lock:

            return self.current_task

    # ======================================
    # SET TASK STATUS
    # ======================================

    def set_status(self, status):

        if status not in self.VALID_STATUSES:
            raise ValueError("Geçersiz görev durumu.")

        with self.lock:

            if self.current_task is None:
                raise RuntimeError("Aktif görev bulunamadı.")

            self.current_task["status"] = status
            self.current_task["updated_at"] = self.get_time()

            if status == "running":
                if self.current_task["started_at"] is None:
                    self.current_task["started_at"] = self.get_time()

            if status in {
                "completed",
                "failed",
                "cancelled"
            }:
                self.current_task["completed_at"] = self.get_time()

            self.save()

            return True

    # ======================================
    # UPDATE STEP
    # ======================================

    def update_step(
        self,
        step_index,
        status,
        result=None,
        error=None
    ):

        if status not in self.VALID_STEP_STATUSES:
            raise ValueError("Geçersiz adım durumu.")

        with self.lock:

            if self.current_task is None:
                raise RuntimeError("Aktif görev bulunamadı.")

            steps = self.current_task["steps"]

            if not 0 <= step_index < len(steps):
                raise IndexError("Görev adımı bulunamadı.")

            step = steps[step_index]

            step["status"] = status

            if status == "running":
                step["started_at"] = self.get_time()

            if status in {
                "completed",
                "failed",
                "skipped"
            }:
                step["completed_at"] = self.get_time()

            if result is not None:
                step["result"] = str(result)[:5000]

            if error is not None:
                step["error"] = str(error)[:5000]

            self.current_task["current_step"] = step_index

            self.current_task["completed_steps"] = sum(
                1 for item in steps
                if item["status"] == "completed"
            )

            self.current_task["failed_steps"] = sum(
                1 for item in steps
                if item["status"] == "failed"
            )

            self.current_task["updated_at"] = self.get_time()

            if status == "failed":
                self.current_task["last_error"] = str(error)[:5000]

            self.save()

            return True

    # ======================================
    # PROGRESS
    # ======================================

    def get_progress(self):

        with self.lock:

            if self.current_task is None:
                return {
                    "total": 0,
                    "completed": 0,
                    "failed": 0,
                    "percentage": 0
                }

            steps = self.current_task["steps"]

            total = len(steps)

            completed = sum(
                1 for step in steps
                if step["status"] == "completed"
            )

            failed = sum(
                1 for step in steps
                if step["status"] == "failed"
            )

            percentage = (
                round(completed / total * 100)
                if total else 0
            )

            return {
                "total": total,
                "completed": completed,
                "failed": failed,
                "percentage": percentage
            }

    # ======================================
    # RESUME INFORMATION
    # ======================================

    def get_pending_steps(self):

        with self.lock:

            if self.current_task is None:
                return []

            return [
                step
                for step in self.current_task["steps"]
                if step["status"] in {
                    "pending",
                    "failed"
                }
            ]

    # ======================================
    # CLEAR TASK
    # ======================================

    def clear_task(self):

        with self.lock:

            self.current_task = None

            if self.state_file.exists():
                self.state_file.unlink()

            return True
