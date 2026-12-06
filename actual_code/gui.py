import tkinter as tk
import tkinter.ttk as ttk
from matplotlib.backend_bases import key_press_handler
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import random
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

def create_search_window(window, dataset):
    searchWindow = tk.Toplevel(master = window)
    searchWindow.title("Search Menu")
    searchWindow.geometry("960x540")

    searchbarframe = tk.Frame(searchWindow)
    searchbarframe.pack(side=tk.TOP, anchor="n",fill=tk.X, padx=10, pady=(8,4))

    searchresultsframe = tk.Frame(searchWindow)
    searchresultsframe.pack(side=tk.TOP, anchor="n", fill=tk.X, padx=10, pady=(8,4), expand=True)

    searchEntryData = tk.StringVar(value="Enter Query")
    searchEntry = tk.Entry(searchbarframe, justify="left", textvariable=searchEntryData)

    searchtypes = ["Name","Age","Gender","Blood Type","Medical Condition","Date of Admission", "Doctor", "Hospital", "Insurance Provider",
                   "Billing Amount", "Room Number", "Admission Type", "Discharge Date", "Medication", "Test Results"]
    searchcombodata = tk.StringVar(value="Type")
    searchCombo = ttk.Combobox(searchbarframe, textvariable=searchcombodata, values=searchtypes,state="readonly",width=20)

    searchButton = tk.Button(searchbarframe, text="Search", command=lambda: getSearchResults(dataset, searchEntryData.get(), searchcombodata.get(), searchresultsframe))

    searchEntry.pack(side=tk.LEFT, expand=True, fill=tk.X)
    searchCombo.pack(side=tk.LEFT)
    searchButton.pack(side=tk.LEFT)

    searchWindow.grab_set()

def getSearchResults(dataset, searchquery, searchtype, searchresultsframe):
    # empties data from old queries
    for child in searchresultsframe.winfo_children():
        child.destroy()

    # checks a valid query was made
    if not searchquery or not searchtype or searchquery == "Enter Query" or searchtype == "Type":
        noQueryLabel = tk.Label(searchresultsframe, text="Please enter a query and select a type.")
        noQueryLabel.pack()
        return

    # retrieves records
    searchresults = analysis.patient_search(dataset, searchquery, searchtype)

    # checks if there are no search results
    if len(searchresults) <= 0:
        noResultsLabel = tk.Label(searchresultsframe, text="No matching records found.")
        noResultsLabel.pack()
        return

    # displays search results
    searchlabels = []
    for result_id, result in enumerate(searchresults):
        searchlabel = tk.Label(searchresultsframe, text=f"{result_id}: {result}")
        searchlabels.append([result_id, searchlabel])
        searchlabel.pack()
    

def create_visualisation_window(window, dataset):
    visualisationWindow = tk.Toplevel(master=window)
    visualisationWindow.title("Visualisation Menu")
    visualisationWindow.geometry("960x540")
    fig = Figure(figsize=(5,4), dpi=100)
    ax = fig.add_subplot()
    canvas = FigureCanvasTkAgg(fig, master= visualisationWindow)
    canvas.draw()

    opt_x, opt_y, opt_stat = create_visualisation_dropdowns(
        visualisationWindow, 
        on_selection_change=lambda category, metric, statistic: handle_selection_change(
            ax, canvas, dataset, category, metric, statistic
        )
    )

    toolbar = NavigationToolbar2Tk(canvas, visualisationWindow)
    toolbar.update()
    toolbar.pack(side=tk.BOTTOM, fill=tk.X)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    update_visualisation(ax, canvas, dataset, opt_x.get(), opt_y.get(), opt_stat.get())

    visualisationWindow.grab_set()

    return opt_x, opt_y, opt_stat

def handle_combobox_change(on_selection_change, opt_x, opt_y, opt_stat):
    on_selection_change(opt_x.get(), opt_y.get(), opt_stat.get())

def create_visualisation_dropdowns(visualisationWindow, on_selection_change):
    controls_frame = tk.Frame(visualisationWindow)
    controls_frame.pack(side=tk.TOP, anchor="w", padx=10, pady=(8,4))

    # options for dropdown fields for x axis and y axis
    x_axis_options = ["Medical Condition", "Admission Type"]
    y_axis_options = ["Length of Stay", "Billing Amount"]
    statistics_options = ["Mean", "Median", "Mode", "Minimum","Maximum","Standard deviation", "Range"]


    # variables storing current dropdown selections
    opt_x = tk.StringVar(value="Select x-axis")
    opt_y = tk.StringVar(value="Select y-axis")
    opt_stat = tk.StringVar(value="Select statistic")


    x_axis_combo = ttk.Combobox(controls_frame, textvariable=opt_x, values=x_axis_options,state="readonly",width=20)
    y_axis_combo = ttk.Combobox(controls_frame, textvariable=opt_y, values=y_axis_options,state="readonly",width=20)
    stat_combo = ttk.Combobox(controls_frame, textvariable=opt_stat, values=statistics_options,state="readonly", width=20)

    x_axis_combo.bind("<<ComboboxSelected>>", lambda _event: handle_combobox_change(on_selection_change, opt_x, opt_y, opt_stat))
    y_axis_combo.bind("<<ComboboxSelected>>", lambda _event: handle_combobox_change(on_selection_change, opt_x, opt_y, opt_stat))
    stat_combo.bind("<<ComboboxSelected>>", lambda _event: handle_combobox_change(on_selection_change, opt_x, opt_y, opt_stat))

    x_axis_combo.pack(side=tk.LEFT, padx=(0,12))
    y_axis_combo.pack(side=tk.LEFT, padx=(0,12))
    stat_combo.pack(side=tk.LEFT)

    return opt_x, opt_y, opt_stat

def handle_selection_change(ax, canvas, dataset, category, metric, statistic):
    update_visualisation(ax, canvas, dataset, category, metric, statistic)

def update_visualisation(ax, canvas, dataset, category, metric, statistic):
    ax.clear()

    if not category or not metric or not statistic or category == "Select x-axis" or metric == "Select y-axis" or statistic == "Select statistic":
        ax.set_title("Select both a category, a metric, and a statistic")
        canvas.draw()
        return

    if not dataset:
        ax.set_title("No Data Available")
        canvas.draw()
        return

    grouped_stats = analysis.numeric_by_field(dataset, category=category, metric=metric)
    labels = []
    averages = []
    for group, stats in grouped_stats.items():
        labels.append(group)
        averages.append(stats[statistic])

    colors = ["b","g","r","c","m","y"]
    barcolor = random.choice(colors)

    ax.bar(labels, averages, color=barcolor)
    if statistic == "Mode":
        ax.set_title(f'Modal {metric} by {category}')
        ax.set_ylabel(f'Modal {metric}')
    elif statistic == "Standard deviation":
        ax.set_title(f'Standard deviation of {metric} by {category}')
        ax.set_ylabel(f'Standard deviation of {metric}')
    elif statistic == "Range":
        ax.set_title(f'Range of {metric}s by {category}')
        ax.set_ylabel(f'Range of {metric}s')
    else:
        ax.set_title(f'{statistic} {metric} by {category}')
        ax.set_ylabel(f'{statistic} {metric}')
    ax.set_xlabel(category)
    ax.tick_params(axis="x", rotation=20)
    fig = ax.figure
    canvas.draw()


def add_main_components(window, dataset):
    add_title_menu(window, dataset)

def add_title_menu(window, dataset):
    titleframe = tk.Frame(window)
    titleframe.grid(row=0, column=0)
    title = tk.Label(titleframe)
    widgets["title"] = title
    title.config(text="Healthcare Dashboard Main Menu", font=("Montserrat", 20))
    title.grid(row=0, column=0)
    searchbutton = tk.Button(titleframe)
    widgets["searchbutton"] = searchbutton
    searchbutton.config(text="Search data", font=("Montserrat",12), command=lambda: create_search_window(titleframe, dataset))
    searchbutton.grid(row=1, column=0)
    visualisationbutton = tk.Button(titleframe)
    widgets["visualisationbutton"] = visualisationbutton
    visualisationbutton.config(text="Open Visualisation Menu", font=("Montserrat",12), command=lambda: create_visualisation_window(titleframe, dataset))
    visualisationbutton.grid(row=2, column=0)
    

def run():
    window = create_main_window()
    dataset = open_csv("healthcare_dataset.csv")
    dataset = analysis.length_of_stay(dataset)
    add_main_components(window, dataset)
    window.mainloop()

if __name__ == "__main__":
    run()