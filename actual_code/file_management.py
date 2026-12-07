import csv
import datetime
import re
from tkinter import messagebox

# Fixes the "name" field of the dataset
def name_fix(name):
    '''function name_fix(name)
    
    parameters:
    name: desired name to fix (required)
    
    returns:
    name with select prefixes, suffixes, and whitespace removed and capitalisation corrected
    '''
    regex_pattern_prefix = r"^(Mr|Mrs|Ms|Dr|Miss)\.?\s+"
    regex_pattern_suffix = r",?\s+(DDS|MD|PhD|DVM)\.?$"
    name_fixed_prefix = re.sub(regex_pattern_prefix, "", name, flags=re.IGNORECASE)
    name_fixed_suffix = re.sub(regex_pattern_suffix, "", name_fixed_prefix, flags=re.IGNORECASE)
    name_no_whitespace = " ".join(name_fixed_suffix.split())
    return name_no_whitespace.title()

def date_converter(date):
    '''Converts dates given in format %d/%m/%Y to datetime objects'''
    date_string = date
    date_obj = datetime.datetime.strptime(date_string, "%d/%m/%Y").date()
    return date_obj

def open_csv(filename):
    '''function open_csv
    
    parameters:
    filename: desired file to open in csv format (required)
    
    returns:
    list of dictionaries containing every entry in the dataset, with standardised formatting
    '''
    reformattedData = []
    # only csv files that share the same columns as the dataset can be read in this implementation
    # opens an error log to write error messages while parsing csv file
    with open("data_cleaning_log.txt", "w") as error_log:
        # opens csv file with latin-1 encoding to stop special characters crashing program
        try:
            with open(filename, "r", encoding="latin-1") as csvfile:
                csvreader = csv.DictReader(csvfile)
                # loops through csv data and corrects each row
                for rowid, row in enumerate(csvreader, start=2):
                    record_log = f"{datetime.datetime.now()}: Cleaning: Row {rowid}: "
                    try:
                        if row["Name"] != name_fix(row["Name"]):
                            row["Name"] = name_fix(row["Name"])
                            record_log += f" Corrected ({row["Name"]})."

                        if row["Age"] != int(row["Age"]):
                            row["Age"] = int(row["Age"])
                            record_log += f" Corrected ({row["Age"]})."

                        if row["Date of Admission"] != date_converter(row["Date of Admission"]):
                            row["Date of Admission"] = date_converter(row["Date of Admission"])
                            record_log += f" Corrected ({row["Date of Admission"].strftime("%d/%m/%Y")})."

                        temp_billing_amount = float(row["Billing Amount"]
                                                    .replace("£","")
                                                    .replace(",","")
                                                    .replace(" ",""))
                        if temp_billing_amount < 0:
                            error_log.write(f"{datetime.datetime.now()}: Warning: Row {rowid}: Negative billing amount ({temp_billing_amount}). Skipped\n")
                            continue
                        row["Billing Amount"] = round(temp_billing_amount, 2)
                        record_log += f" Rounded ({row["Billing Amount"]})."

                        if row["Room Number"] != int(row["Room Number"]):
                            row["Room Number"] = int(row["Room Number"])
                            record_log += f" Corrected ({row["Room Number"]})."

                        if row["Discharge Date"] != date_converter(row["Discharge Date"]):
                            row["Discharge Date"] = date_converter(row["Discharge Date"])
                            record_log += f" Corrected ({row["Discharge Date"].strftime("%d/%m/%Y")})."

                        reformattedData.append(row)
                        error_log.write(f"{record_log}\n")
                    # outputs any errors in log instead of exiting program
                    except ValueError as e:
                        error_log.write(f'{datetime.datetime.now()}: Error: Row {rowid}: Type conversion failed ({e}). Skipped.\n')
            return reformattedData
        except FileNotFoundError:
            error_log.write(f'{datetime.datetime.now()}: Error: File name {filename} not found.\n')
            return []


def _build_export_filepath(filename):
    filename = filename.strip()
    if not filename:
        return ""
    if filename.lower().endswith(".csv"):
        return filename
    return f"{filename}.csv"

def _collect_export_fieldnames(dataset):
    fieldnames = []
    for record in dataset:
        for key in record.keys():
            if key not in fieldnames:
                fieldnames.append(key)
    return fieldnames

def export_records_to_csv(selection_window, export_window, dataset, filename):
    if not dataset:
        messagebox.showwarning("No Data", "There are no selected records to export.", parent = export_window)
        return

    filepath = _build_export_filepath(filename)
    if not filepath:
        messagebox.showwarning("Missing File Name", "Please enter a file name before exporting", parent=export_window)
        return

    fieldnames = _collect_export_fieldnames(dataset)
    try:
        with open(filepath, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for record in dataset:
                formatted_row = {}
                for col in fieldnames:
                    val = record.get(col, "")
                    if isinstance(val, datetime.date):
                        formatted_row[col] = val.strftime("%d/%m/%Y")
                    else:
                        formatted_row[col] = val
                writer.writerow(formatted_row)
    except OSError as exc:
        messagebox.showerror("Export Failed",f"Could not save CSV file:\n{exc}", parent=export_window)
        return

    messagebox.showinfo("Export Complete", f"Exported {len(dataset)} record(s) to {filepath}.", parent=export_window)
    export_window.destroy()
    selection_window.destroy()
            

if __name__ == "__main__":
    csvfile = "healthcare_dataset.csv"
    data = open_csv(csvfile)