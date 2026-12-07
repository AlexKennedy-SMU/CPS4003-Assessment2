from file_management import open_csv
import statistics as stats
import datetime 

def open_full_data(filename):
    '''Opens dataset with all additional fields added'''
    with open("data_cleaning_log.txt", "a") as datalog:
        data = open_csv(filename)
        if not data:
            return
        data = length_of_stay(data)
        data = billing_per_day_of_stay(data)
        data = add_admission_period(data, "Admission Month")
        datalog.write(f"{datetime.datetime.now()}: Added length of stay, billing per day of stay, and admission period columns successfully.")
    return data

def calculate_record_count(data: list[dict]):
    return len(data)

def calculate_numeric_list(data: list[dict], dictkey: str):
    '''Generates numeric_list for use in calculate_numeric_statistics based on dataset'''
    if len(data) > 1:
        numeric_list = []
        for row in data:
            numeric_list.append(row[dictkey])
        return numeric_list
    elif len(data) == 1:
        return "Not enough data found."
    else:
        return "No data found"

def calculate_numeric_statistics(numeric_list: list):
    '''Function calculate_numeric_statistics
    
    parameters:
    numeric_list: list: data used to calculate
    
    returns:
    mean, median, mode, minumum, maximum, standard deviation, range, of numeric_list.
    '''
    if len(numeric_list) != 0:
        numeric_list = sorted(numeric_list)
        mean = stats.mean(numeric_list)
        median = stats.median(numeric_list)
        mode = stats.mode(numeric_list)
        minimum = min(numeric_list)
        maximum = max(numeric_list)
        try:
            standard_deviation = stats.stdev(numeric_list)
        except stats.StatisticsError:
            standard_deviation = None
        numeric_range = maximum - minimum
        numeric_stats_dict = {"Mean": mean,
                        "Median": median,
                        "Mode": mode,
                        "Minimum": minimum,
                        "Maximum": maximum,
                        "Standard deviation": standard_deviation,
                        "Range": numeric_range}
        return numeric_stats_dict
    else:
        return None


def frequency_analysis(data: list[dict], dictkey: str):
    '''Function frequency_analysis
    
    parameters:
    data: list[dict]: dataset to analyse,
    dictkey: str: column name to search for
    
    returns:
    dictionary made of keys of column values with totals'''
    frequency_dict = {}
    for row in data:
        if row[dictkey] in frequency_dict.keys():
            frequency_dict[row[dictkey]] = frequency_dict[row[dictkey]] + 1
        else:
            frequency_dict[row[dictkey]] = 1
    return frequency_dict

def add_admission_period(data: list[dict], dictkey: str = "Admission Month"):
    '''Adds an YYYY-MM admission period string to each record for frequency analysis'''
    if not data:
        return 
    for row in data:
        admission_date = row.get("Date of Admission")
        if isinstance(admission_date, datetime.date):
            row[dictkey] = admission_date.strftime("%Y-%m")
        else:
            row[dictkey] = "Unknown"
    return data

def query_confirm(searchquery: str, valuetocheck):
    '''Checks datatype of search data and changes query to match'''
    if isinstance(valuetocheck, bool):
        raise ValueError("Boolean search queries not supported")
    if isinstance(valuetocheck, int):
        return int(searchquery.replace(",",""))
    if isinstance(valuetocheck, float):
        return float(searchquery.replace(",",""))
    if isinstance(valuetocheck, datetime.date):
        return datetime.datetime.strptime(searchquery, "%d/%m/%Y").date()
    return searchquery

def patient_search(data: list[dict], searchquery: str, searchtype: str):
    '''Function patient_search
    
    parameters:
    data: list[dict]: dataset to search
    searchquery: str: user entered search query
    searchtype: str: user selected search type
    
    returns:
    list of matching search results
    '''
    searchquery = searchquery.strip()
    if not searchquery or not data:
        return []
    
    samplevalue = data[0][searchtype]
    
    try:
        searchquery = query_confirm(searchquery, samplevalue)
    except ValueError:
        return []
    
    searchresults = []
    for row in data:
        valuetocheck = row[searchtype]
        if searchtype in ["Gender", "Blood Type"]:
            if searchquery.lower() == valuetocheck.lower():
                searchresults.append(row)
        elif isinstance(searchquery, str):
            if searchquery.lower() in valuetocheck.lower():
                searchresults.append(row)
        elif valuetocheck == searchquery:
            searchresults.append(row)
        pass
    return searchresults

def length_of_stay(data: list[dict]):
    '''Calculates length of stay in days for each record and adds it to each record'''
    if not data:
        return
    for row in data:
        date_admission = row["Date of Admission"]
        date_discharge = row["Discharge Date"]
        length_of_stay = date_discharge - date_admission
        days_stayed = length_of_stay.days
        row["Length of Stay"] = days_stayed
    return data

def numeric_by_field(data: list[dict], category: str, metric: str):
    '''Function numeric_by_field

    parameters:
    data: list[dict]: dataset to organise.
    category: str: category values are organised on.
    metric: str: metric that are organised into categories.

    returns:
    category_dict: dict{str: dict}
    '''
    category_dict = {}
    for row in data:
        if row[category] in category_dict.keys():
            category_dict[row[category]].append(row[metric])
        else:
            category_dict[row[category]] = [row[metric]]
    for key, items in category_dict.items():
        category_dict[key] = calculate_numeric_statistics(items)
    return category_dict

def billing_per_day_of_stay(data: list[dict]):
    '''Calculates billing per day of stay in days for each record and adds it to each record'''
    if not data:
        return
    for row in data:
        total_billing = row["Billing Amount"]
        length_of_stay = row["Length of Stay"]
        if length_of_stay <= 0:
            billing_per_day = total_billing
        else:
            billing_per_day = round(total_billing / length_of_stay, 2)
        row["Billing per Day"] = billing_per_day
    return data

def convert_to_date(date: str):
    '''Converts date to datetime object'''
    date = date.strip()
    if not date:
        return None
    return datetime.datetime.strptime(date, "%d/%m/%Y").date()

def filter_by_date_range(data: list[dict], date_field: str = "Date of Admission", start_date: str = "", end_date:str = ""):
    '''Returns list of filtered data between the two dates'''

    if not data:
        return []

    start_date = convert_to_date(start_date)
    end_date = convert_to_date(end_date)

    if start_date and end_date and start_date > end_date:
        raise ValueError("Start date cannot be after end date.")

    filtered = []
    for row in data:
        record_date = row.get(date_field)
        if not isinstance(record_date, datetime.date):
            continue
        if start_date and record_date < start_date:
            continue
        if end_date and record_date > end_date:
            continue
        filtered.append(row)
    return filtered



def run():
    csvfile = "healthcare_dataset.csv"
    patient_data = open_full_data(csvfile)
    print(calculate_record_count(patient_data))
    age_data = calculate_numeric_list(patient_data, "Age")
    print(calculate_numeric_statistics(age_data))
    billing_data = calculate_numeric_list(patient_data, "Billing Amount")
    print(calculate_numeric_statistics(billing_data))
    stay_data = calculate_numeric_list(patient_data, "Length of Stay")
    print(calculate_numeric_statistics(stay_data))
    # print(patient_search(patient_data, "david", "Name"))


if __name__ == "__main__":
    run()