
import pyautogui
from datetime import datetime
from pathlib import Path


class KZScreen:

    def __init__(self):
        self.screenshot_directory = (
            Path(__file__).resolve().parent.parent / "screenshots"
        )

    def get_screen_size(self):
        """Ekran çözünürlüğünü döndürür."""

        size = pyautogui.size()

        return {
            "width": size.width,
            "height": size.height
        }

    def capture_screen(self):
        """Ekranın görüntüsünü belleğe alır."""

        try:
            screenshot = pyautogui.screenshot()
            return screenshot

        except Exception as error:
            raise RuntimeError(
                f"Ekran görüntüsü alınamadı: {error}"
            )

    def save_screenshot(self, image=None):
        """Ekran görüntüsünü yerel screenshots klasörüne kaydeder."""

        try:
            if image is None:
                image = self.capture_screen()

            self.screenshot_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            filename = datetime.now().strftime(
                "screen_%Y%m%d_%H%M%S.png"
            )

            file_path = self.screenshot_directory / filename

            image.save(file_path)

            return str(file_path)

        except Exception as error:
            raise RuntimeError(
                f"Ekran görüntüsü kaydedilemedi: {error}"
            )

    def get_screen_info(self):
        """Ekran bilgilerini döndürür."""

        size = self.get_screen_size()

        return {
            "resolution": f"{size['width']}x{size['height']}",
            "width": size["width"],
            "height": size["height"]
        }
