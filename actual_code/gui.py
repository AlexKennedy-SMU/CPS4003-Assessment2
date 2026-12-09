import tkinter as tk
import tkinter.ttk as ttk
from tkinter import messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from file_management import export_records_to_csv
import analysis
import datetime
import csv

widgets = {}

'''
Create main window
'''

def create_main_window():
    '''Creates main window'''
    window = tk.Tk()
    window.title("Healthcare Dashboard")
    window.geometry("960x540")
    window.config(padx=10,pady=10)
    return window

'''
Create search window
'''

def create_search_window(window, dataset):
    '''Creates search window and allows search functionality'''
    searchWindow = tk.Toplevel(master = window)
    searchWindow.title("Search Menu")
    searchWindow.geometry("960x540")

    searchbarframe = tk.Frame(searchWindow)
    searchbarframe.pack(side=tk.TOP, anchor="n",fill=tk.X, padx=10, pady=(8,4))

    searchoptionsframe = tk.Frame(searchWindow)
    searchoptionsframe.pack(side=tk.TOP, anchor="w", fill=tk.BOTH, padx=10, pady=(8,4))

    searchresultsframe = tk.Frame(searchWindow)
    searchresultsframe.pack(side=tk.TOP, anchor="n", fill=tk.BOTH, padx=10, pady=(8,4), expand=True)


    searchtypes = ["Name","Age","Gender","Blood Type","Medical Condition","Date of Admission", "Doctor", "Hospital", "Insurance Provider",
                   "Billing Amount", "Room Number", "Admission Type", "Discharge Date", "Medication", "Test Results", "Length of Stay", "Billing per Day", "Admission Month"]

    searchtree = ttk.Treeview(searchresultsframe, columns=searchtypes, show="headings", selectmode="extended")
    searchtree.bind("<<TreeviewSelect>>", lambda _event: update_selected_button_visibility(searchtree, use_selected_button))
    vscroll = ttk.Scrollbar(searchresultsframe, orient="vertical", command=searchtree.yview)
    hscroll = ttk.Scrollbar(searchresultsframe, orient="horizontal", command=searchtree.xview)
    searchtree.configure(yscrollcommand=vscroll.set, xscrollcommand=hscroll.set)
    for col in searchtypes:
        searchtree.heading(col, text=col, command=lambda c=col: sort_treeview(searchtree, searchtypes, c, False))
        searchtree.column(col, width=120, minwidth=80, anchor="w")

    searchEntryData = tk.StringVar(value="Enter Query")
    searchEntry = tk.Entry(searchbarframe, justify="left", textvariable=searchEntryData, fg="grey")
    searchEntry.bind("<FocusIn>", lambda event: on_entry_focus_in(event, searchEntry, searchEntryData))
    searchEntry.bind("<FocusOut>", lambda event: on_entry_focus_out(event, searchEntry, searchEntryData))

    searchcombodata = tk.StringVar(value="Type")
    searchCombo = ttk.Combobox(searchbarframe, textvariable=searchcombodata, values=searchtypes,state="readonly",width=20)

    search_state = {"records_by_id": {},
                    "active_results": []
                    }

    searchButton = tk.Button(searchbarframe, text="Search", command=lambda: get_search_results(searchWindow, dataset, searchEntryData.get(), searchcombodata.get(), searchtree, searchtypes, search_state))

    filter_button = ttk.Menubutton(searchoptionsframe, text="Filter")
    filter_button.pack(side=tk.LEFT, pady=10)

    date_filter_state = {"date_field": "Date of Admission",
                         "start_date": "",
                         "end_date": ""
                         }

    display_all_button = tk.Button(searchoptionsframe, text="Display All", command=lambda: show_all_records(dataset, search_state, date_filter_state, searchtree, searchtypes))
    display_all_button.pack(side=tk.LEFT, padx=(0,8))

    filter_menu = tk.Menu(filter_button, tearoff=False)
    filter_menu.add_command(label="Filter by Date of Admission...", command=lambda: prompt_and_apply_date_filter(searchWindow, dataset, search_state, "Date of Admission", date_filter_state, searchtree, searchtypes))
    filter_menu.add_command(label="Filter by Discharge Date...", command=lambda: prompt_and_apply_date_filter(searchWindow, dataset, search_state, "Discharge Date", date_filter_state, searchtree, searchtypes))
    filter_menu.add_separator()
    filter_menu.add_command(label="Clear Date Filter", command=lambda: clear_date_filter(search_state, date_filter_state, searchtree, searchtypes))
    filter_button.configure(menu=filter_menu)


    selectallvalue = tk.BooleanVar()
    selectcheckbox = tk.Checkbutton(searchoptionsframe, text="Select All", variable=selectallvalue, command=lambda: toggle_select_all(searchtree, selectallvalue))
    use_selected_button = tk.Button(searchoptionsframe, text="Use Selected", command=lambda: handle_use_selected(searchWindow, searchtree, search_state))


    searchEntry.pack(side=tk.LEFT, expand=True, fill=tk.X)
    searchCombo.pack(side=tk.LEFT)
    searchButton.pack(side=tk.LEFT)

    selectcheckbox.pack(side=tk.LEFT)

    vscroll.pack(side=tk.RIGHT, fill=tk.Y)
    hscroll.pack(side=tk.BOTTOM, fill=tk.X)
    searchtree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    searchWindow.grab_set()

def show_all_records(dataset, search_state, date_filter_state, tree, columns):
        all_records = list(dataset)
        search_state["active_results"] = all_records
        clear_date_filter(search_state, date_filter_state, tree, columns)

def apply_date_filter_dialog(dialog, dataset, search_state, date_field, from_var, to_var, date_filter_state, tree, columns):
    start_str = from_var.get().strip()
    end_str = to_var.get().strip()
    source = search_state.get("active_results") or dataset

    try:
        filtered = analysis.filter_by_date_range(source, date_field, start_str, end_str)
    except ValueError as exc:
        messagebox.showwarning("Invalid Date", f"{exc}\nPlease use DD/MM/YYYY", parent=dialog)
        return

    if not filtered:
        messagebox.showinfo("No Results",f"No records found for {date_field} in the selected range.", parent=dialog)

    date_filter_state["date_field"] = date_field
    date_filter_state["start_date"] = start_str
    date_filter_state["end_date"] = end_str
    search_state["filtered_results"] = filtered
    populate_search_treeview(tree, columns, filtered, search_state)
    dialog.destroy()

def clear_date_filter(search_state, date_filter_state, tree, columns):
    date_filter_state["date_field"] = "Date of Admission"
    date_filter_state["start_date"] = ""
    date_filter_state["end_date"] = ""
    search_state.pop("filtered_results", None)

    restored_records = search_state.get("active_results", [])
    populate_search_treeview(tree, columns, restored_records, search_state)

def prompt_and_apply_date_filter(parent, dataset, search_state, date_field, date_filter_state, tree, columns):
    dialog = tk.Toplevel(master=parent)
    dialog.title(f"Filter {date_field}")
    dialog.geometry("480x270")
    dialog.resizable(False, False)

    tk.Label(dialog, text=f"Filter by {date_field} (DD/MM/YYYY)").pack(pady=(12,6))

    from_row = tk.Frame(dialog)
    from_row.pack(pady=4)
    tk.Label(from_row, text="From:", width=8, anchor="e").pack(side=tk.LEFT, padx=(0,6))
    from_var = tk.StringVar(value=date_filter_state["start_date"])
    tk.Entry(from_row, textvariable=from_var, width=16).pack(side=tk.LEFT)

    to_row = tk.Frame(dialog)
    to_row.pack(pady=4)
    tk.Label(to_row, text="To:", width=8, anchor="e").pack(side=tk.LEFT, padx=(0,6))
    to_var = tk.StringVar(value=date_filter_state["end_date"])
    tk.Entry(to_row, textvariable=to_var, width=16).pack(side=tk.LEFT)

    button_row = tk.Frame(dialog)
    button_row.pack(pady=(10,8))
    tk.Button(button_row, text="Apply", command=lambda: apply_date_filter_dialog(dialog, dataset, search_state, date_field, from_var, to_var, date_filter_state, tree, columns)).pack(side=tk.LEFT, padx=(0,8))
    tk.Button(button_row, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT)

    dialog.grab_set()

def on_entry_focus_in(_event, entry, entry_var):
    if entry_var.get() == "Enter Query":
        entry_var.set("")
        entry.config(fg="black")

def on_entry_focus_out(_event, entry, entry_var):
    if not entry_var.get().strip():
        entry_var.set("Enter Query")
        entry.config(fg="grey")

def get_selected_treeview_rows(tree, search_state):
    records_by_id = search_state.get("records_by_id", {})
    selected_records = []

    for item_id in tree.selection():
        if item_id in records_by_id:
            selected_records.append(records_by_id[item_id])

    return selected_records

def toggle_select_all(tree, select_all_var):
    if select_all_var.get():
        tree.selection_set(tree.get_children(""))
    else:
        tree.selection_remove(*tree.selection())

def update_selected_button_visibility(tree, button):
    if tree.selection():
        if not button.winfo_manager():
            button.pack(side=tk.LEFT, padx=(8,0))
    else:
        button.pack_forget()

def handle_use_selected(parent, tree, search_state):
    selected_records = get_selected_treeview_rows(tree, search_state)
    if not selected_records:
        messagebox.showwarning("No Selection", "Please select at least one record first.", parent=parent)
        return
    print(f"Selected {len(selected_records)} record(s)")
    search_state["selected_records"] = selected_records
    create_selected_window(parent, selected_records)
    return selected_records

def _treeview_sort_key(tree, col, item):
    raw_val = tree.set(item, col)
    if col in ("Date of Admission", "Discharge Date"):
        try:
            return (0, datetime.datetime.strptime(raw_val.strip(), "%d/%m/%Y").date())
        except ValueError:
            return (1, raw_val)
    if col != "Metric":
        if raw_val in ("", "N/A", "-"):
            return (2, 0.0)
        try:
            return (0, float(raw_val))
        except ValueError:
            return (1, raw_val)
    return (0, raw_val)

def sort_treeview(tree, columns, col, descending):
    if not tree.get_children(""):
        return
    data = []
    for item in tree.get_children(""):
        data.append((_treeview_sort_key(tree, col, item), item))
    data.sort(reverse=descending)
    for index, (val, item) in enumerate(data):
        tree.move(item, "", index)

    if descending:
        arrow = " ▼"
    else:
        arrow = " ▲"
    for header_col in columns:
        if header_col == col:
            tree.heading(header_col, text=f"{header_col}{arrow}", command=lambda c=col, d=not descending: sort_treeview(tree, columns, c, d))
        else:
            tree.heading(header_col, text=header_col, command=lambda c=header_col: sort_treeview(tree, columns, c, False))

def reset_treeview_headings(tree, columns):
    for col in columns:
        tree.heading(col, text=col, command=lambda c=col: sort_treeview(tree, columns, c, False))

def populate_search_treeview(tree, columns, results, search_state):
    tree.delete(*tree.get_children())
    reset_treeview_headings(tree,columns)
    search_state["records_by_id"] = {}
    search_state["selected_records"] = []

    record_results = {}
    for result in results:
        row = []
        for col in columns:
            val = result.get(col, "")
            if col in ["Date of Admission", "Discharge Date"] and isinstance(val, datetime.date):
                row.append(val.strftime("%d/%m/%Y"))
            else:
                row.append(val)
        record_id = tree.insert("", tk.END, values=row)
        record_results[record_id] = result
    search_state["records_by_id"] = record_results

def get_search_results(parent, dataset, searchquery, searchtype, searchtree, columns, search_state):
    # checks a valid query was made
    if not searchquery or not searchtype or searchquery == "Enter Query" or searchtype == "Type":
        messagebox.showwarning("Invalid Search", "Please enter a search query and select a search type.", parent=parent)
        return

    # retrieves records
    searchresults = analysis.patient_search(dataset, searchquery, searchtype)

    # checks if there are no search results
    if not searchresults:
        messagebox.showinfo("No results", f"No matching records found for {searchquery} in {searchtype}.", parent=parent)
        search_state.pop("active_results", None)
        populate_search_treeview(searchtree, columns, [], search_state)
        return

    search_state["active_results"] = searchresults
    populate_search_treeview(searchtree, columns, searchresults, search_state)
    

'''
Creating Selected Window
'''

def create_selected_window(window, dataset):
    selectedWindow = tk.Toplevel(master=window)
    selectedWindow.title("Selection Menu")
    selectedWindow.geometry("480x270")

    visualisationtitle = tk.Label(selectedWindow, text=f"Selection Menu: {len(dataset)} selected.")
    visualisationtitle.pack()

    visualisationoption = tk.Button(selectedWindow, text="Open Visualisation Menu", command=lambda: create_visualisation_window(selectedWindow, dataset))
    visualisationoption.pack()

    exportoption = tk.Button(selectedWindow, text="Export Selected Data", command=lambda: create_export_window(selectedWindow, dataset))
    exportoption.pack()

    datasetsummaryoption = tk.Button(selectedWindow, text="Open Data Summary Menu", command=lambda: create_dataset_summary_window(selectedWindow, dataset))
    datasetsummaryoption.pack()

    selectedWindow.grab_set()

'''
Creating Export Window
'''

def create_export_window(window, dataset):
    exportWindow = tk.Toplevel(master=window)
    exportWindow.title(f"Exporting {len(dataset)} record(s)")
    exportWindow.geometry("480x270")

    exporttitle = tk.Label(exportWindow, text=f"Export Menu: exporting {len(dataset)} record(s)")

    exportentry = tk.Frame(exportWindow)
    fileprompt = tk.Label(exportentry, text="File name")
    filename = tk.StringVar()
    filenameentry = tk.Entry(exportentry, textvariable=filename)
    fileend = tk.Label(exportentry, text=".csv")

    exportbuttonframe = tk.Frame(exportWindow)
    exportbutton = tk.Button(exportbuttonframe, text="Export as .csv", command=lambda: export_records_to_csv(window, exportWindow, dataset, filename.get()))

    exporttitle.pack(side=tk.TOP)
    exportentry.pack()
    exportbuttonframe.pack()
    fileprompt.pack(side=tk.LEFT)
    filenameentry.pack(side=tk.LEFT)
    fileend.pack(side=tk.LEFT)
    exportbutton.pack()

    exportWindow.grab_set()


'''
Creating Visualisation Window
'''

def create_visualisation_window(window, dataset):
    visualisationWindow = tk.Toplevel(master=window)
    visualisationWindow.title("Visualisation Menu")
    visualisationWindow.geometry("960x540")
    fig = Figure(figsize=(5,4), dpi=100)
    ax = fig.add_subplot()
    canvas = FigureCanvasTkAgg(fig, master= visualisationWindow)
    canvas.draw()

    opt_x, opt_y, opt_stat, opt_colour = create_visualisation_dropdowns(
        visualisationWindow, 
        on_selection_change=lambda category, metric, statistic, colour: handle_selection_change(
            ax, canvas, dataset, category, metric, statistic, colour
        )
    )

    toolbar = NavigationToolbar2Tk(canvas, visualisationWindow)
    toolbar.update()
    toolbar.pack(side=tk.BOTTOM, fill=tk.X)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    update_visualisation(ax, canvas, dataset, opt_x.get(), opt_y.get(), opt_stat.get(), opt_colour.get())

    visualisationWindow.grab_set()

    return opt_x, opt_y, opt_stat, opt_colour

def handle_combobox_change(on_selection_change, opt_x, opt_y, opt_stat, opt_colour):
    on_selection_change(opt_x.get(), opt_y.get(), opt_stat.get(), opt_colour.get())

def create_visualisation_dropdowns(visualisationWindow, on_selection_change):
    controls_frame = tk.Frame(visualisationWindow)
    controls_frame.pack(side=tk.TOP, anchor="w", padx=10, pady=(8,4))

    # options for dropdown fields for x axis and y axis
    x_axis_options = ["Medical Condition", "Admission Type", "Gender", "Blood Type", "Medication", "Test Results", "Admission Month"]
    y_axis_options = ["Length of Stay", "Billing Amount", "Billing per Day", "Age", "Record Count"]
    statistics_options = ["Mean", "Median", "Mode", "Minimum","Maximum","Standard deviation", "Range"]
    colour_options = ["blue","green","red","cyan","magenta","yellow", "deepskyblue"]


    # variables storing current dropdown selections
    opt_x = tk.StringVar(value="Select x-axis")
    opt_y = tk.StringVar(value="Select y-axis")
    opt_stat = tk.StringVar(value="Select statistic")
    opt_colour = tk.StringVar(value="deepskyblue")


    x_axis_combo = ttk.Combobox(controls_frame, textvariable=opt_x, values=x_axis_options,state="readonly",width=20)
    y_axis_combo = ttk.Combobox(controls_frame, textvariable=opt_y, values=y_axis_options,state="readonly",width=20)
    stat_combo = ttk.Combobox(controls_frame, textvariable=opt_stat, values=statistics_options,state="readonly", width=20)
    colour_combo = ttk.Combobox(controls_frame, textvariable=opt_colour, values=colour_options, state="readonly", width=20)

    x_axis_combo.bind("<<ComboboxSelected>>", lambda _event: handle_combobox_change(on_selection_change, opt_x, opt_y, opt_stat, opt_colour))
    y_axis_combo.bind("<<ComboboxSelected>>", lambda _event: handle_y_axis_change(on_selection_change, opt_x, opt_y, opt_stat, opt_colour, stat_combo, colour_combo))
    stat_combo.bind("<<ComboboxSelected>>", lambda _event: handle_combobox_change(on_selection_change, opt_x, opt_y, opt_stat, opt_colour))
    colour_combo.bind("<<ComboboxSelected>>", lambda _event: handle_combobox_change(on_selection_change, opt_x, opt_y, opt_stat, opt_colour))

    x_axis_combo.pack(side=tk.LEFT, padx=(0,12))
    y_axis_combo.pack(side=tk.LEFT, padx=(0,12))
    colour_combo.pack(side=tk.LEFT)

    return opt_x, opt_y, opt_stat, opt_colour

def handle_y_axis_change(on_selection_change, opt_x, opt_y, opt_stat, opt_colour, stat_combo, colour_combo):
    update_statistic_combo_visibility(opt_y.get(), stat_combo, colour_combo)
    on_selection_change(opt_x.get(), opt_y.get(), opt_stat.get(), opt_colour.get())

def _get_frequency_series(dataset, category):
    counts = analysis.frequency_analysis(dataset, category)
    if category == "Admission Month":
        items = sorted(counts.items(), key=lambda pair: pair[0])
    else:
        items = list(counts.items())
    labels = []
    values = []
    for label, count in items:
        labels.append(str(label))
        values.append(count)

    return labels, values

def update_statistic_combo_visibility(y_axis_combo_value, stat_combo, colour_combo):
    uses_statistics = bool(y_axis_combo_value) and y_axis_combo_value not in ("Select y-axis", "Record Count")
    if uses_statistics:
        if not stat_combo.winfo_manager():
            stat_combo.pack(side=tk.LEFT, padx=(0,12), before=colour_combo)
    else:
        if stat_combo.winfo_manager():
            stat_combo.pack_forget()

def handle_selection_change(ax, canvas, dataset, category, metric, statistic, colour):
    update_visualisation(ax, canvas, dataset, category, metric, statistic, colour)

def update_visualisation(ax, canvas, dataset, category, metric, statistic, colour):
    ax.clear()
    criteria = (not category or not metric or 
                category == "Select x-axis" or metric == "Select y-axis")

    if criteria:
        ax.set_title("Select a category and a metric")
        canvas.draw()
        return

    if not dataset:
        ax.set_title("No Data Available")
        canvas.draw()
        return

    if metric == "Record Count":
        labels, values = _get_frequency_series(dataset, category)
        title = f"Record Count by {category}"
        y_label = "Number of Records"
    else:
        if not metric or not statistic or metric == "Select y-axis" or statistic == "Select statistic":
            ax.set_title("Select a category, a metric, and a statistic")
            canvas.draw()
            return

        grouped_stats = analysis.numeric_by_field(dataset, category=category, metric=metric)
        labels = []
        values = []
        for group, stats in grouped_stats.items():
            labels.append(group)
            values.append(stats[statistic])

        statistic_label = _format_statistic_label(metric, statistic)
        title = f"{statistic_label} by {category}"
        y_label = f"{statistic_label}"

    positions = list(range(len(labels)))
    if category == "Admission Month":
        labels.sort()
        ax.plot(positions, values, color=colour, marker="o", markersize=3)
    else:
        ax.bar(labels, values, color=colour)
    ax.set_title(title)
    ax.set_ylabel(y_label)
    ax.set_xlabel(category)

    if len(labels) > 12:
        step = 6
        tick_positions = []
        tick_labels = []
        for i in range(0, len(labels), step):
            tick_positions.append(i)
            tick_labels.append(labels[i])
        ax.set_xticks(tick_positions)
        ax.set_xticklabels(tick_labels, rotation=35, ha="right")
    else:
        ax.set_xticks(positions)
        ax.set_xticklabels(labels, rotation=20, ha="right")


    
    fig = ax.figure
    fig.tight_layout()
    canvas.draw()

def _format_statistic_label(metric, statistic):
    if statistic == "Mode":
        return f'Modal {metric}'
    elif statistic == "Standard deviation":
        return f'Standard deviation of {metric}'
    elif statistic == "Range":
        return f'Range of {metric}s'
    else:
        return f'{statistic} {metric}'

'''
Creating Dataset Summary Window 
'''

def create_dataset_summary_window(window, dataset):
    datasetSummaryWindow = tk.Toplevel(master=window)
    datasetSummaryWindow.title("Dataset Summary Menu")
    datasetSummaryWindow.geometry("960x540")

    headerframe = tk.Frame(datasetSummaryWindow)
    headerframe.pack(side=tk.TOP)
    title = tk.Label(headerframe, text= "Dataset Summary")
    title.pack()

    recordcount = tk.Label(headerframe, text=f"Total Records: {len(dataset)}")
    recordcount.pack()

    tableframe = tk.Frame(datasetSummaryWindow)
    tableframe.pack(side=tk.TOP)

    columns = ["Metric", "Mean","Median","Mode","Minimum","Maximum","Standard deviation","Range"]

    summarytree = ttk.Treeview(tableframe, columns=columns, show="headings", height=8)

    for col in columns:
        summarytree.heading(col, text=col, command=lambda c=col: sort_treeview(summarytree, columns, c, False))
        if col == "Metric":
            width= 190
            anchor = tk.W
        elif col == "Standard deviation":
            width = 135
            anchor = tk.E
        else:
            width = 100
            anchor = tk.E
        summarytree.column(col, width=width, anchor=anchor)

    vscroll = ttk.Scrollbar(tableframe, orient="vertical", command=summarytree.yview)
    hscroll = ttk.Scrollbar(tableframe, orient="horizontal", command=summarytree.xview)
    summarytree.configure(yscrollcommand=vscroll.set, xscrollcommand=hscroll.set)

    vscroll.pack(side=tk.RIGHT, fill=tk.Y)
    hscroll.pack(side=tk.BOTTOM, fill=tk.X)
    summarytree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    _populate_summary_tree(summarytree, dataset)

    diagnosticframe = tk.LabelFrame(datasetSummaryWindow, text="Data Quality and Outlier Check (IQR)", padx=10, pady=6)
    diagnosticframe.pack(side=tk.TOP, fill=tk.X, padx=10, pady=(8,4))

    diagnostictext = _format_quality_and_outliers(dataset)
    diagnosticlabel = tk.Label(diagnosticframe, text=diagnostictext, justify=tk.LEFT, anchor="w")
    diagnosticlabel.pack(side=tk.LEFT, fill=tk.X)



    datasetSummaryWindow.grab_set()

def _format_summary_value(value):
    if value is None:
        return "N/A"
    if isinstance(value, float):
        return f'{value:.2f}'
    return str(value)

def extract_metric_values(dataset, metric):
    values = []
    for row in dataset:
        value = row.get(metric)
        if isinstance(value, (int, float)):
            values.append(value)
        elif value is not None and value != "":
            try:
                values.append(float(value))
            except (TypeError, ValueError):
                pass
    return values

def _populate_summary_tree(tree, dataset):
    for item in tree.get_children():
        tree.delete(item)

    if not dataset:
        tree.insert("", tk.END, values=("No data loaded", "-", "-", "-", "-", "-", "-", "-"))
        return

    metrics = [
        ("Length of Stay", "Length of Stay (days)"),
        ("Billing Amount", "Billing Amount (£)"),
        ("Billing per Day", "Billing per Day (£/day)"),
        ("Age", "Age (years)")
    ]
    stat_keys = ["Mean","Median","Mode","Minimum","Maximum","Standard deviation","Range"]

    for metric_key, metric_label in metrics:
        values = extract_metric_values(dataset, metric_key)
        numeric_stats = analysis.calculate_numeric_statistics(values)

        if numeric_stats is None:
            row_values = [metric_label] + ["N/A"] * len(stat_keys)
        else:
            row_values = [metric_label]
            for stat_key in stat_keys:
                row_values.append(_format_summary_value(numeric_stats.get(stat_key)))
        tree.insert("", tk.END, values=tuple(row_values))

def _format_quality_and_outliers(dataset):
    if not dataset:
        return "Data Quality and Outliers: No data loaded."

    quality = analysis.summarise_data_quality(dataset)
    lines = []
    lines.append(
        f"Discharge Before Admission: {quality.get("discharge_before_admission", 0)} | "
        f"Zero Billing Records: {quality.get("zero_billing_count", 0)}"
    )

    missing_parts = []
    missing_counts = quality.get("missing_field_counts", {})
    for field, count in missing_counts.items():
        if count > 0:
            missing_parts.append(f"{field}: {count}")
    if missing_parts:
        lines.append("Missing / Blank Fields -> " + ", ".join(missing_parts))
    else:
        lines.append("Missing / Blank Fields -> None detected")

    outlier_metrics = ["Billing Amount", "Length of Stay", "Age"]
    for metric in outlier_metrics:
        outlier_info = analysis.identify_numeric_outliers(dataset, metric)
        count = outlier_info.get("outlier_count", 0)
        low_bound = outlier_info.get("lower_bound")
        high_bound = outlier_info.get("upper_bound")
        if low_bound is not None and high_bound is not None:
            lines.append(
                f"{metric} Outliers (IQR): {count} "
                f"(bounds: {low_bound} to {high_bound})"
            )
        else:
            lines.append(f"{metric} Outliers (IQR): {count} (insufficient data for bounds)")
    return "\n".join(lines)


'''
Assembling GUI
'''

def add_main_components(window, dataset):
    add_title_menu(window, dataset)

def add_title_menu(window, dataset):

    titleframe = tk.Frame(window)
    titleframe.pack(side=tk.TOP)
    title = tk.Label(titleframe)
    widgets["title"] = title
    title.config(text="Healthcare Dashboard Main Menu", font=("Montserrat", 20))
    title.pack()

    maincontentframe = tk.Frame(window)
    maincontentframe.pack()
    searchbutton = tk.Button(maincontentframe)
    widgets["searchbutton"] = searchbutton
    searchbutton.config(text="Search data", font=("Montserrat",12), command=lambda: create_search_window(window, dataset))
    searchbutton.pack()
    visualisationbutton = tk.Button(maincontentframe)
    widgets["visualisationbutton"] = visualisationbutton
    visualisationbutton.config(text="Open Visualisation Menu", font=("Montserrat",12), command=lambda: create_visualisation_window(window, dataset))
    visualisationbutton.pack()
    datasetsummarybutton = tk.Button(maincontentframe)
    widgets["datasetsummarybutton"] = datasetsummarybutton
    datasetsummarybutton.config(text="Open Dataset Summary Menu", font=("Montserrat",12), command=lambda: create_dataset_summary_window(window, dataset))
    datasetsummarybutton.pack()

    footerframe = tk.Frame(window)
    footerframe.pack(side=tk.BOTTOM)
    if not dataset:
        datasetstatus = tk.Label(footerframe, text=f"Dataset: No records loaded.")
        datasetstatus.pack()
        messagebox.showerror("No Dataset Loaded","No Dataset has been loaded.\nExiting the Program", parent=window)
        window.destroy()
        return
    else:
        datasetstatus = tk.Label(footerframe, text=f"Dataset: {len(dataset)} records loaded.")
        skipped = _count_skipped_records("data_cleaning_log.txt")
        skippedstatus = tk.Label(footerframe, text=f"{skipped} record(s) skipped.")
    widgets["datasetstatus"] = datasetstatus
    
    datasetstatus.pack()
    skippedstatus.pack()

def _count_skipped_records(log_path="data_cleaning_log.txt"):
    with open(log_path, "r") as data_log:
            skipped = 0
            for entry in data_log:
                if "Skipped" in entry:
                    skipped += 1
    return skipped

'''
Starting Program
'''  

def run():
    window = create_main_window()
    file_name = "healthcare_dataset.csv"
    dataset = analysis.open_full_data(file_name)
    add_main_components(window, dataset)
    window.mainloop()

if __name__ == "__main__":
    run()