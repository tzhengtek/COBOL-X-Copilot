from .data import DataProgram
from .operations import Operations
from .menu import Menu

def main():
    data = DataProgram()
    ops = Operations(data)
    menu = Menu(ops)

    running = True
    while running:
        menu.display()
        choice = input("Enter your choice (1-4): ")
        running = menu.process_choice(choice)

    print("Exiting the program. Goodbye!")

if __name__ == "__main__":
    main()
