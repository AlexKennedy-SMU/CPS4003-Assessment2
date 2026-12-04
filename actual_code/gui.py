import tkinter as tk
import tkinter.ttk as ttk
from matplotlib.backend_bases import key_press_handler
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

widgets = {}

def create_main_window():
    window = tk.Tk()
    window.title("Healthcare Dashboard")
    window.geometry("960x540")
    window.columnconfigure(0, weight=1)
    window.config(padx=10,pady=10)
    return window

def create_visualisation_window():
    visualisationWindow = tk.Toplevel()
    visualisationWindow.title("Visualisation Menu")
    visualisationWindow.geometry("960x540")
    create_visualisation_dropdowns(visualisationWindow)
    fig = Figure(figsize=(5,4), dpi=100)
    ax = fig.add_subplot()
    canvas = FigureCanvasTkAgg(fig, master= visualisationWindow)
    canvas.draw()
    toolbar = NavigationToolbar2Tk(canvas, visualisationWindow)
    toolbar.update()
    toolbar.pack(side=tk.BOTTOM, fill=tk.X)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    visualisationWindow.grab_set()

def create_visualisation_dropdowns(visualisationWindow):
    controls_frame = tk.Frame(visualisationWindow)
    controls_frame.pack(side=tk.TOP, anchor="w", padx=10, pady=(8,4))
    x_axis_options = ["hello", "world"]
    y_axis_options = ["hello", "there"]
    opt_x = tk.StringVar(value="Select")
    opt_y = tk.StringVar(value="Select")
    x_axis_menu = tk.OptionMenu(controls_frame, opt_x, *x_axis_options)
    y_axis_menu = tk.OptionMenu(controls_frame, opt_y, *y_axis_options)
    x_axis_menu.pack(side=tk.LEFT)
    y_axis_menu.pack(side=tk.LEFT)


def add_main_components(window):
    add_title_menu(window)

def add_title_menu(window):
    title = tk.Label(window)
    widgets["title"] = title
    title.config(text="Healthcare Dashboard Main Menu", font=("Montserrat", 20))
    title.grid(row=0, column=0)
    searchbutton = tk.Button(window)
    widgets["searchbutton"] = searchbutton
    searchbutton.config(text="Search data", font=("Montserrat",12))
    searchbutton.grid(row=1, column=0)
    visualisationbutton = tk.Button(window)
    widgets["visualisationbutton"] = visualisationbutton
    visualisationbutton.config(text="Open Visualisation Menu", font=("Montserrat",12), command=create_visualisation_window)
    visualisationbutton.grid(row=2, column=0)
    

def run():
    window = create_main_window()
    add_main_components(window)
    window.mainloop()

if __name__ == "__main__":
    run()