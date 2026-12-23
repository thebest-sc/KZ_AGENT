
from computer.mouse import KZMouse


def main():

    mouse = KZMouse()

    print("==============================")
    print("       KZ_AGENT MOUSE")
    print("==============================")

    position = mouse.get_position()

    print("Mevcut fare konumu:", position)

    answer = input(
        "Fareyi ekranın ortasına taşımak ister misin? (e/h): "
    ).lower()

    if answer != "e":
        print("Test iptal edildi.")
        return

    center_x = mouse.screen_width // 2
    center_y = mouse.screen_height // 2

    print(mouse.move_to(center_x, center_y))

    print("Yeni fare konumu:", mouse.get_position())

    answer = input("Sol tıklama yapılsın mı? (e/h): ").lower()

    if answer == "e":
        print(mouse.click())

    print("Test tamamlandı!")


if __name__ == "__main__":
    main()
