from file_management import open_csv
import statistics as stats

def calculate_record_count(data: list[dict]):
    return len(data)

def calculate_numeric_statistics(data: list[dict], dictkey: str):
    '''Function calculate_numeric_statistics
    
    parameters:
    data: list[dict]: dataset to analyse,
    dictkey: str: column name to search for
    
    returns:
    mean, median, mode, minumum, maximum, standard deviation, range, of numeric data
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

def patient_search(data: list[dict]):
    pass

def length_of_stay():
    pass

def run():
    csvfile = "healthcare_dataset.csv"
    patient_data = open_csv(csvfile)
    print(calculate_record_count(patient_data))
    print(calculate_numeric_statistics(patient_data, "Age"))
    print(calculate_numeric_statistics(patient_data, "Billing Amount"))


if __name__ == "__main__":
    run()