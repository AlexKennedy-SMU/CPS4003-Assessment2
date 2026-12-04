import tkinter as tk
import tkinter.ttk as ttk
from matplotlib.backend_bases import key_press_handler
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from file_management import open_csv
import analysis

widgets = {}

def create_main_window():
    window = tk.Tk()
    window.title("Healthcare Dashboard")
    window.geometry("960x540")
    window.columnconfigure(0, weight=1)
    window.config(padx=10,pady=10)
    return window

def create_visualisation_window(window, dataset):
    visualisationWindow = tk.Toplevel()
    visualisationWindow.title("Visualisation Menu")
    visualisationWindow.geometry("960x540")
    fig = Figure(figsize=(5,4), dpi=100)
    ax = fig.add_subplot()
    canvas = FigureCanvasTkAgg(fig, master= visualisationWindow)
    canvas.draw()

    opt_x, opt_y = create_visualisation_dropdowns(
        visualisationWindow, 
        on_selection_change=lambda category, metric: handle_selection_change(
            ax, canvas, dataset, category, metric
        )
    )

    toolbar = NavigationToolbar2Tk(canvas, visualisationWindow)
    toolbar.update()
    toolbar.pack(side=tk.BOTTOM, fill=tk.X)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    update_visualisation(ax, canvas, dataset, opt_x.get(), opt_y.get())

    visualisationWindow.grab_set()

    return opt_x, opt_y

def create_visualisation_dropdowns(visualisationWindow, on_selection_change):
    controls_frame = tk.Frame(visualisationWindow)
    controls_frame.pack(side=tk.TOP, anchor="w", padx=10, pady=(8,4))

    x_axis_options = ["Medical Condition", "Admission Type"]
    y_axis_options = ["Length of Stay", "Billing Amount"]

    opt_x = tk.StringVar(value="Select")
    opt_y = tk.StringVar(value="Select")

    x_axis_menu = tk.OptionMenu(controls_frame, opt_x, *x_axis_options, command=lambda _value: on_selection_change(opt_x.get(), opt_y.get()))
    y_axis_menu = tk.OptionMenu(controls_frame, opt_y, *y_axis_options, command=lambda _value: on_selection_change(opt_x.get(), opt_y.get()))

    x_axis_menu.pack(side=tk.LEFT, padx=(0,12))
    y_axis_menu.pack(side=tk.LEFT)

    return opt_x, opt_y

def handle_selection_change(ax, canvas, dataset, category, metric):
    update_visualisation(ax, canvas, dataset, category, metric)

def update_visualisation(ax, canvas, dataset, category, metric):
    ax.clear()

    if not category or not metric or category == "Select" or metric == "Select":
        ax.set_title("Select both a category and a metric")
        canvas.draw()
        return

    if not dataset:
        ax.set_title("No Data Available")
        canvas.draw()
        return

    grouped_stats = analysis.numeric_by_field(dataset, category=category, metric=metric)
    labels = []
    means = []
    for group, stats in grouped_stats.items():
        labels.append(group)
        means.append(stats["mean"])

    ax.bar(labels, means)
    ax.set_title(f'Mean {metric} by {category}')
    ax.set_xlabel(category)
    ax.set_ylabel(f'Mean {metric}')
    ax.tick_params(axis="x", rotation=20)
    fig = ax.figure
    canvas.draw()


def add_main_components(window, dataset):
    add_title_menu(window, dataset)

def add_title_menu(window, dataset):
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
    visualisationbutton.config(text="Open Visualisation Menu", font=("Montserrat",12), command=lambda: create_visualisation_window(window, dataset))
    visualisationbutton.grid(row=2, column=0)
    

def run():
    window = create_main_window()
    dataset = open_csv("healthcare_dataset.csv")
    dataset = analysis.length_of_stay(dataset)
    add_main_components(window, dataset)
    window.mainloop()

if __name__ == "__main__":
    run()