from file_management import open_csv
import statistics as stats
import datetime 

def calculate_record_count(data: list[dict]):
    return len(data)

def calculate_numeric_statistics(data: list[dict], dictkey: str):
    '''Function calculate_numeric_statistics
    
    parameters:
    data: list[dict]: dataset to analyse,
    dictkey: str: column name to search for
    
    returns:
    mean, median, mode, minumum, maximum, standard deviation, range, of numeric data.
    If there is no data or the length of the data is >1, will return a status message
    '''
    if len(data) > 1:
        numeric_list = []
        for row in data:
            numeric_list.append(row[dictkey])
        numeric_list = sorted(numeric_list)
        mean = stats.mean(numeric_list)
        median = stats.median(numeric_list)
        mode = stats.mode(numeric_list)
        minimum = min(numeric_list)
        maximum = max(numeric_list)
        standard_deviation = stats.stdev(numeric_list)
        numeric_range = maximum - minimum
        numeric_stats_dict = {"mean": mean,
                          "median": median,
                          "mode": mode,
                          "minimum": minimum,
                          "maximum": maximum,
                          "standard_deviation": standard_deviation,
                          "numeric_range": numeric_range}
        return numeric_stats_dict
    elif len(data) == 1:
        return "Not enough data found."
    else:
        return "No data found"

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
        if isinstance(searchquery, str):
            if searchquery.lower() in valuetocheck.lower():
                searchresults.append(row)
        elif valuetocheck == searchquery:
            searchresults.append(row)
        pass
    return searchresults

def length_of_stay(data: list[dict]):
    '''Calculates length of stay in days for each record and adds it to each record'''
    for row in data:
        date_admission = row["Date of Admission"]
        date_discharge = row["Discharge Date"]
        length_of_stay = date_discharge - date_admission
        days_stayed = length_of_stay.days
        row["Length of Stay"] = days_stayed
    return data

def days_stayed_disease(data: list[dict]):
    pass



def run():
    csvfile = "healthcare_dataset.csv"
    patient_data = open_csv(csvfile)
    patient_data = length_of_stay(patient_data)
    print(calculate_record_count(patient_data))
    print(calculate_numeric_statistics(patient_data, "Age"))
    print(calculate_numeric_statistics(patient_data, "Billing Amount"))
    print(calculate_numeric_statistics(patient_data, "Length of Stay"))
    # print(patient_search(patient_data, "david", "Name"))


if __name__ == "__main__":
    run()