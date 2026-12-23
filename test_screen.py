
from computer.screen import KZScreen


def main():

    screen = KZScreen()

    print("KZ_AGENT SCREEN TEST")
    print("--------------------")

    info = screen.get_screen_info()

    print("Ekran çözünürlüğü:", info["resolution"])

    input("Ekran görüntüsü almak için ENTER'a bas...")

    image = screen.capture_screen()

    print("Görüntü alındı!")
    print("Görüntü boyutu:", image.size)

    path = screen.save_screenshot(image)

    print("Görüntü kaydedildi:")
    print(path)


if __name__ == "__main__":
    main()
