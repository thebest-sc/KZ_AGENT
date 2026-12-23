
import threading
import time

import config

from core.executor import KZExecutor
from core.task_state import KZTaskState
from core.verifier import KZVerifier


class KZTaskEngine:

    def __init__(self, executor=None, state=None, verifier=None):

        self.executor = executor or KZExecutor()
        self.state = state or KZTaskState()
        self.verifier = verifier or KZVerifier()

        self.lock = threading.RLock()
        self.stop_event = threading.Event()

        self.is_running = False

    # ======================================
    # CALLBACK
    # ======================================

    def notify(self, callback, event):

        if callback is None:
            return

        try:
            callback(event)
        except Exception as error:
            print("KZ_TASK_ENGINE callback hatası:", error)

    # ======================================
    # PREPARE TASK
    # ======================================

    def prepare_task(self, plan):

        if not isinstance(plan, dict):
            raise ValueError("Görev planı geçersiz.")

        goal = plan.get("goal")
        steps = plan.get("steps")

        if not isinstance(goal, str) or not goal.strip():
            raise ValueError("Görev açıklaması geçersiz.")

        if not isinstance(steps, list) or not steps:
            raise ValueError("Görev adımları bulunamadı.")

        if len(steps) > config.MAX_TASK_STEPS:
            raise ValueError("Maksimum görev adımı aşıldı.")

        for index, step in enumerate(steps):

            if not isinstance(step, dict):
                raise ValueError(f"{index + 1}. adım geçersiz.")

            if not isinstance(step.get("action"), str):
                raise ValueError(f"{index + 1}. adımın eylemi eksik.")

            if not isinstance(step.get("parameters", {}), dict):
                raise ValueError(f"{index + 1}. adımın parametreleri geçersiz.")

        with self.lock:

            current = self.state.get_task()

            if current and current.get("status") in {
                "pending",
                "approved",
                "running",
                "paused"
            }:
                raise RuntimeError(
                    "Devam eden bir görev var. Önce onu tamamla veya durdur."
                )

            return self.state.create_task(
                goal=goal,
                steps=steps
            )

    # ======================================
    # APPROVE TASK
    # ======================================

    def approve_task(self):

        task = self.state.get_task()

        if task is None:
            raise RuntimeError("Onaylanacak görev bulunamadı.")

        if task.get("status") != "pending":
            raise RuntimeError("Görev onay beklemiyor.")

        self.state.set_status("approved")

        return True

    # ======================================
    # STOP / PAUSE
    # ======================================

    def request_stop(self):

        self.stop_event.set()
        return True

    def reset_stop(self):

        self.stop_event.clear()

    # ======================================
    # EXECUTE STEP
    # ======================================

    def execute_step(self, step):

        result = self.executor.execute({
            "goal": "KZ_AGENT görev adımı",
            "steps": [
                {
                    "action": step["action"],
                    "parameters": step["parameters"]
                }
            ]
        })

        if not isinstance(result, str):
            raise RuntimeError("Executor geçerli sonuç döndürmedi.")

        if result.startswith("[1] HATA:"):
            raise RuntimeError(result)

        if not result.startswith("[1] BAŞARILI:"):
            raise RuntimeError(
                "Executor sonucu anlaşılamadı: " + result[:1000]
            )

        return result

    # ======================================
    # VERIFY STEP
    # ======================================

    def verify_step(self, step):

        result = self.verifier.verify(step)

        if not isinstance(result, dict):
            raise RuntimeError("Verifier geçersiz sonuç döndürdü.")

        if result.get("success") is not True:
            raise RuntimeError(
                result.get(
                    "message",
                    "İşlem sonucu doğrulanamadı."
                )
            )

        return result

    # ======================================
    # PROGRESS
    # ======================================

    def build_progress_event(
        self,
        task,
        step_index,
        event_type,
        message=""
    ):

        progress = self.state.get_progress()

        return {
            "event": event_type,
            "task_id": task["task_id"],
            "goal": task["goal"],
            "current_step": step_index + 1,
            "total_steps": progress["total"],
            "completed_steps": progress["completed"],
            "failed_steps": progress["failed"],
            "percentage": progress["percentage"],
            "message": message
        }

    # ======================================
    # RUN TASK
    # ======================================

    def run_task(self, progress_callback=None):

        if not self.lock.acquire(blocking=False):
            raise RuntimeError("Görev motoru zaten çalışıyor.")

        try:

            if self.is_running:
                raise RuntimeError("Zaten çalışan bir görev var.")

            task = self.state.get_task()

            if task is None:
                raise RuntimeError("Çalıştırılacak görev bulunamadı.")

            if task.get("status") not in {"approved", "paused"}:
                raise RuntimeError(
                    "Görev onaylanmamış veya çalıştırılabilir durumda değil."
                )

            running_steps = [
                index
                for index, step in enumerate(task["steps"])
                if step["status"] == "running"
            ]

            if running_steps:

                index = running_steps[0]

                message = (
                    "Önceki oturumda bir işlem yarıda kalmış olabilir. "
                    "Güvenlik nedeniyle tekrar çalıştırılmadı."
                )

                self.state.update_step(
                    index,
                    "failed",
                    error=message
                )

                self.state.set_status("failed")

                self.notify(
                    progress_callback,
                    self.build_progress_event(
                        task,
                        index,
                        "failed",
                        message
                    )
                )

                return {
                    "success": False,
                    "status": "failed",
                    "message": message
                }

            self.reset_stop()
            self.is_running = True

            start_time = time.monotonic()

            self.state.set_status("running")

            steps = task["steps"]
            total = len(steps)

            self.notify(
                progress_callback,
                self.build_progress_event(
                    task,
                    0,
                    "started",
                    "Görev başlatıldı."
                )
            )

            for index, step in enumerate(steps):

                if step["status"] == "completed":
                    continue

                if step["status"] in {"failed", "skipped"}:

                    self.state.set_status("failed")

                    return {
                        "success": False,
                        "status": "failed",
                        "message": "İncelenmesi gereken bir adım var."
                    }

                if self.stop_event.is_set():

                    self.state.set_status("paused")

                    message = "Görev kullanıcı tarafından duraklatıldı."

                    self.notify(
                        progress_callback,
                        self.build_progress_event(
                            task,
                            index,
                            "paused",
                            message
                        )
                    )

                    return {
                        "success": False,
                        "status": "paused",
                        "message": message
                    }

                elapsed = time.monotonic() - start_time

                if elapsed >= config.TASK_MAX_RUNTIME:

                    self.state.set_status("paused")

                    return {
                        "success": False,
                        "status": "paused",
                        "message": "Görev süresi doldu."
                    }

                self.state.update_step(
                    index,
                    "running"
                )

                self.notify(
                    progress_callback,
                    self.build_progress_event(
                        task,
                        index,
                        "step_started",
                        f"{index + 1}/{total}. adım yürütülüyor."
                    )
                )

                try:

                    execution_result = self.execute_step(step)

                    verification_result = self.verify_step(step)

                    final_result = (
                        execution_result
                        + "\nDOĞRULAMA: "
                        + verification_result["message"]
                    )

                    self.state.update_step(
                        index,
                        "completed",
                        result=final_result
                    )

                    self.notify(
                        progress_callback,
                        self.build_progress_event(
                            task,
                            index,
                            "step_completed",
                            final_result
                        )
                    )

                except Exception as error:

                    message = str(error)

                    self.state.update_step(
                        index,
                        "failed",
                        error=message
                    )

                    self.state.set_status("failed")

                    self.notify(
                        progress_callback,
                        self.build_progress_event(
                            task,
                            index,
                            "failed",
                            message
                        )
                    )

                    return {
                        "success": False,
                        "status": "failed",
                        "message": message,
                        "failed_step": index + 1
                    }

            self.state.set_status("completed")

            final_progress = self.state.get_progress()

            message = "Bütün adımlar yürütüldü ve doğrulandı."

            self.notify(
                progress_callback,
                {
                    "event": "completed",
                    "task_id": task["task_id"],
                    "goal": task["goal"],
                    "current_step": total,
                    "total_steps": total,
                    "completed_steps": final_progress["completed"],
                    "failed_steps": final_progress["failed"],
                    "percentage": 100,
                    "message": message
                }
            )

            return {
                "success": True,
                "status": "completed",
                "message": message,
                "progress": final_progress
            }

        finally:

            self.is_running = False
            self.lock.release()

    # ======================================
    # RESUME TASK
    # ======================================

    def resume_task(self, progress_callback=None):

        task = self.state.get_task()

        if task is None:
            raise RuntimeError("Devam ettirilecek görev bulunamadı.")

        if task.get("status") != "paused":
            raise RuntimeError("Görev duraklatılmış değil.")

        return self.run_task(progress_callback)

    # ======================================
    # STATUS
    # ======================================

    def get_status(self):

        task = self.state.get_task()

        if task is None:
            return None

        return {
            "task_id": task["task_id"],
            "goal": task["goal"],
            "status": task["status"],
            "progress": self.state.get_progress(),
            "steps": task["steps"]
        }
