import tkinter as tk
import tkinter.ttk as ttk


def create_window():
    window = tk.Tk()
    window.title("Healthcare Dashboard")
    window.geometry("300x100")
    window.columnconfigure(0, weight=1)
    window.config(padx=10,pady=10)
    window.state("zoomed")
    return window

def add_components(window):
    add_title_menu(window)

def add_title_menu(window):
    title = tk.Label(window)
    title.config(text="Healthcare Dashboard Main Menu", font=("Montserrat", 20))
    title.grid(row=0, column=0)
    searchbutton = tk.Button(window)
    searchbutton.config(text="Search data", font=("Montserrat",12))
    searchbutton.grid(row=1, column=0)

def run():
    window = create_window()
    add_components(window)
    window.mainloop()

if __name__ == "__main__":
    run()