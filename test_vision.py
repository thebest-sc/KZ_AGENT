
from computer.screen import KZScreen
from core.vision import KZVision


def main():

    print("==============================")
    print("       KZ_AGENT VISION")
    print("==============================")

    screen = KZScreen()
    vision = KZVision()

    print("\nEkran görüntüsü alınıyor...")

    screenshot = screen.capture_screen()

    print("Görüntü alındı.")
    print("\nAI ekranı analiz ediyor...\n")

    result = vision.analyze(
        screenshot,
        "Ekranda gördüğün şeyleri Türkçe olarak açıkla. "
        "Açık pencereleri, simgeleri ve önemli arayüz "
        "öğelerini belirt."
    )

    print("==============================")
    print("       ANALİZ SONUCU")
    print("==============================")
    print(result)


if __name__ == "__main__":
    main()
