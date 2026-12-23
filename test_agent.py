
from core.agent import KZAgent


def main():

    print("================================")
    print("          KZ_AGENT")
    print("       COMPUTER CONTROL")
    print("================================")

    agent = KZAgent()

    print("\nÖrnek görev:")
    print("Not Defteri'ne Hello from KZ_AGENT! yaz.")

    task = input("\nKZ_AGENT'e görev ver: ")

    agent.run(task)


if __name__ == "__main__":
    main()
