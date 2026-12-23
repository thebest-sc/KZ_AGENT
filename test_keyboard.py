
from computer.keyboard import KZKeyboard


def main():

    keyboard = KZKeyboard()

    print("==============================")
    print("       KZ_AGENT KEYBOARD")
    print("==============================")

    print("Klavye testi başlıyor.")

    input("Not Defteri'ni aç ve metin alanına tıkla. ENTER'a bas...")

    print(keyboard.type_text("Hello from KZ_AGENT!"))

    print(keyboard.press("enter"))

    print(keyboard.type_text("KZ_AGENT keyboard system is working."))

    print("Test tamamlandı!")


if __name__ == "__main__":
    main()
