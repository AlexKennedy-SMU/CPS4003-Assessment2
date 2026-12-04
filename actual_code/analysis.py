from file_management import open_csv
import statistics as stats

def calculate_record_count(data: list[dict]):
    return len(data)

def calculate_age_statistics(data: list[dict]):
    '''Function calculate_age_statistics
    
    parameters:
    data: list[dict]
    
    returns:
    mean, median, mode, minumum, maximum, standard deviation, range, of age data
    '''
    if len(data) != 0:
        age_list = []
        for row in data:
            age_list.append(row["Age"])
        age_list = sorted(age_list)
        mean = stats.mean(age_list)
        median = stats.median(age_list)
        mode = stats.mode(age_list)
        minimum = min(age_list)
        maximum = max(age_list)
        standard_deviation = stats.stdev(age_list)
        age_range = maximum - minimum
        age_stats_dict = {"mean": mean,
                          "median": median,
                          "mode": mode,
                          "minimum": minimum,
                          "maximum": maximum,
                          "standard_deviation": standard_deviation,
                          "age_range": age_range}
        return age_stats_dict
    else:
        return "No data found."

def frequency_analysis(data: list[dict]):
    gender_dict = {}
    blood_dict = {}
    disease_dict = {}
    hospital_dict = {}
    provider_dict = {}
    admissiontype_dict = {}
    medication_dict = {}
    results_dict = {}
    for row in data:
        rowdata = []
        

def gender_analysis(data: list[dict]):
    pass

def blood_analysis(data: list[dict]):
    pass

def disease_analysis(data: list[dict]):
    pass

def hospital_analysis(data: list[dict]):
    pass

def provider_analysis(data: list[dict]):
    pass

def admissiontype_analysis(data: list[dict]):
    pass

def medication_analysis(data: list[dict]):
    pass

def results_analysis(data: list[dict]):
    pass

def run():
    csvfile = "healthcare_dataset.csv"
    patient_data = open_csv(csvfile)
    print(calculate_record_count(patient_data))
    print(calculate_age_statistics(patient_data))


if __name__ == "__main__":
    run()