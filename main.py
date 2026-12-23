import tkinter as tk
from interface.app import KZAgentApp


def main():

    root = tk.Tk()

    app = KZAgentApp(root)

    root.mainloop()


if __name__ == "__main__":
    main()