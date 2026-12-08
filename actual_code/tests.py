import datetime
import pytest
from file_management import name_fix, date_converter, open_csv, _build_export_filepath, _collect_export_fieldnames
import analysis

@pytest.fixture
def sample_records():
    return [
        {
            "Name": "John Smith",
            "Age": 45,
            "Gender": "Male",
            "Blood Type": "O+",
            "Medical Condition": "Diabetes",
            "Date of Admission": datetime.date(2024, 1, 10),
            "Doctor": "Dr. Adams",
            "Hospital": "City General",
            "Insurance Provider": "Aetna",
            "Billing Amount": 2000.0,
            "Room Number": 101,
            "Admission Type": "Emergency",
            "Discharge Date": datetime.date(2024, 1, 15),
            "Medication": "Metformin",
            "Test Results": "Normal",
        },
        {
            "Name": "Jane Doe",
            "Age": 30,
            "Gender": "Female",
            "Blood Type": "A-",
            "Medical Condition": "Asthma",
            "Date of Admission": datetime.date(2024, 2, 5),
            "Doctor": "Dr. Baker",
            "Hospital": "St Marys",
            "Insurance Provider": "Bupa",
            "Billing Amount": 1500.0,
            "Room Number": 202,
            "Admission Type": "Elective",
            "Discharge Date": datetime.date(2024, 2, 5),
            "Medication": "Salbutamol",
            "Test Results": "Abnormal",
        },
        {
            "Name": "Alice Brown",
            "Age": 60,
            "Gender": "Female",
            "Blood Type": "B+",
            "Medical Condition": "Diabetes",
            "Date of Admission": datetime.date(2024, 2, 20),
            "Doctor": "Dr. Adams",
            "Hospital": "City General",
            "Insurance Provider": "Aetna",
            "Billing Amount": 4500.0,
            "Room Number": 303,
            "Admission Type": "Urgent",
            "Discharge Date": datetime.date(2024, 2, 25),
            "Medication": "Insulin",
            "Test Results": "Inconclusive",
        }
    ]


# file_management.py tests

@pytest.mark.parametrize("name, expected", [
    ("dR. JoHn SmiTH, Md", "John Smith"),
    ("jACqUeLINE jORdaN", "Jacqueline Jordan"),
    ("DR. LaUreN ClaRk DDs","Lauren Clark"),
    ("   robiN   coX   ","Robin Cox"),
    ("ms. Jane Doe","Jane Doe"),
    ("", ""),
])
def test_name_fix(name, expected):
    assert name_fix(name) == expected

def test_date_converter_valid():
    assert date_converter("05/03/2024") == datetime.date(2024, 3, 5)

def test_date_converter_invalid():
    with pytest.raises(ValueError):
        date_converter("2024-03-05")

def test_open_csv_missing_file():
    result = open_csv("file_that_doesnt_exist.csv")
    assert result == [] or result is None

def test_open_csv_cleans_and_skips_invalid_rows(tmp_path):
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text(
        "Name,Age,Gender,Blood Type,Medical Condition,Date of Admission,Doctor,Hospital,"
        "Insurance Provider,Billing Amount,Room Number,Admission Type,Discharge Date,Medication,Test Results\n"
        "dr. bob jones,50,Male,O+,Cancer,10/01/2024,Dr X,Hospital A,Aetna,£1234.567,12,Urgent,15/01/2024,DrugA,Normal\n"
        "Neg Bill,40,Female,A+,Asthma,10/01/2024,Dr X,Hospital A,Aetna,-50.00,14,Elective,12/01/2024,DrugB,Abnormal\n"
        "Bad Age,not_an_age,Male,B+,Diabetes,10/01/2024,Dr X,Hospital A,Aetna,500.00,15,Urgent,12/01/2024,DrugC,Normal\n",
        encoding="latin-1"
        )
    records = open_csv(str(csv_file))
    assert len(records) == 1
    assert records[0]["Name"] == "Bob Jones"
    assert records[0]["Age"] == 50
    assert records[0]["Billing Amount"] == 1234.57
    assert records[0]["Date of Admission"] == datetime.date(2024,1,10)

# analysis.py core and intermediate tests

def test_derived_columns(sample_records):
    enriched = analysis.length_of_stay(sample_records)
    enriched = analysis.billing_per_day_of_stay(enriched)
    enriched = analysis.add_admission_period(enriched)

    # 5 day stay: 2000 / 5 = 400.0
    assert enriched[0]["Length of Stay"] == 5
    assert enriched[0]["Billing per Day"] == 400.0
    assert enriched[0]["Admission Month"] == "2024-01"

    # Same day discharge (0 days): falls back to total billing
    assert enriched[1]["Length of Stay"] == 0
    assert enriched[1]["Billing per Day"] == 1500.0
    assert enriched[1]["Admission Month"] == "2024-02"

def test_calculate_numeric_statistics():
    result = analysis.calculate_numeric_statistics([10, 20, 20, 30])
    assert result["Mean"] == 20
    assert result["Median"] == 20.0
    assert result["Mode"] == 20
    assert result["Minimum"] == 10
    assert result["Maximum"] == 30
    assert result["Range"] == 20
    assert result["Standard deviation"] is not None

def test_calculate_numeric_statistics_empty_and_single():
    assert analysis.calculate_numeric_statistics([]) is None
    single = analysis.calculate_numeric_statistics([42])
    assert single["Mean"] == 42
    assert single["Standard deviation"] is None

def test_frequency_analysis(sample_records):
    counts = analysis.frequency_analysis(sample_records, "Medical Condition")
    assert counts == {"Diabetes": 2, "Asthma": 1}

def test_patient_search_exact_and_partial(sample_records):
    # partial case insensitive match on Name
    name_hits = analysis.patient_search(sample_records, "alice", "Name")
    assert len(name_hits) == 1
    assert name_hits[0]["Name"] == "Alice Brown"

    # exact match on gender ("Male" must not match "Female")
    male_hits = analysis.patient_search(sample_records, "male", "Gender")
    assert len(male_hits) == 1
    assert male_hits[0]["Name"] == "John Smith"

    # invalid integer search returns empty list
    invalid_age = analysis.patient_search(sample_records, "abc", "Age")
    assert invalid_age == []

def test_filter_by_date_range(sample_records):
    feb_records = analysis.filter_by_date_range(sample_records, "Date of Admission", "01/02/2024", "29/02/2024")
    assert len(feb_records) == 2

    with pytest.raises(ValueError):
        analysis.filter_by_date_range(sample_records, "Date of Admission", "28/02/2024", "01/02/2024")

# analysis.py edge cases

# date and filtering

def test_convert_to_date_valid_and_blank():
    assert analysis.convert_to_date("15/06/2024") == datetime.date(2024, 6, 15)
    assert analysis.convert_to_date("  ") is None

@pytest.mark.parametrize("bad_date", ["2024-06-15", "32/01/2024", "not-a-date"])
def test_convert_to_date_invalid_raises(bad_date):
    with pytest.raises(ValueError):
        analysis.convert_to_date(bad_date)

def test_filter_by_date_range_boundary_and_no_matches(sample_records):
    # inclusive boundary check on date of admission
    exact_day = analysis.filter_by_date_range(sample_records, "Date of Admission", "10/01/2024", "10/01/2024")
    assert len(exact_day) == 1
    assert exact_day[0]["Name"] == "John Smith"

    # Valid range with no matching records returns empty list
    no_hits = analysis.filter_by_date_range(sample_records, "Date of Admission", "01/01/2020", "31/12/2020")
    assert no_hits == []

# search and grouping

def test_patient_search_numeric_and_missing_query(sample_records):
    age_hits = analysis.patient_search(sample_records, "45", "Age")
    assert len(age_hits) == 1
    assert age_hits[0]["Name"] == "John Smith"

    blank_hits = analysis.patient_search(sample_records, "     ", "Name")
    assert blank_hits == []

def test_numeric_by_field_grouping(sample_records):
    enriched = analysis.length_of_stay(sample_records)
    enriched = analysis.billing_per_day_of_stay(enriched)
    grouped = analysis.numeric_by_field(enriched, "Medical Condition", "Billing Amount")

    assert "Diabetes" in grouped
    assert "Asthma" in grouped
    assert grouped["Diabetes"]["Minimum"] == 2000.0
    assert grouped["Diabetes"]["Maximum"] == 4500.0

# data loading, error conditions and export helpers
def test_open_full_data_missing_returns_none():
    result = analysis.open_full_data("definitely_missing_dataset.csv")
    assert result is None

def test_export_helpers_formatting(sample_records):
    assert _build_export_filepath("  report_out  ") == "report_out.csv"
    assert _build_export_filepath("report_out.csv") == "report_out.csv"
    assert _build_export_filepath("     ") == ""

    cols = _collect_export_fieldnames(sample_records)
    assert "Name" in cols
    assert "Billing Amount" in cols

# Advanced extension tests

def test_identify_numeric_outliers():
    records = [
        {"Name": "P1", "Billing Amount": 100.0},
        {"Name": "P2", "Billing Amount": 110.0},
        {"Name": "P3", "Billing Amount": 105.0},
        {"Name": "P4", "Billing Amount": 115.0},
        {"Name": "P5", "Billing Amount": 120.0},
        {"Name": "P6", "Billing Amount": 950.0},
    ]
    result = analysis.identify_numeric_outliers(records, "Billing Amount")
    assert result["outlier_count"] == 1
    assert result["outliers"][0]["name"] == "P6"
    assert result["outliers"][0]["direction"] == "High"

def test_identify_numeric_outliers_too_few_records():
    records = [{"Name": "P1", "Billing Amount": 100.0}, {"Name": "P2", "Billing Amount": 500.0}]
    result = analysis.identify_numeric_outliers(records, "Billing Amount")
    assert result["outlier_count"] == 0
    assert result["lower_bound"] is None

def test_summarise_data_quality():
    records = [
        {
            "Name": "Valid Patient",
            "Age": 34,
            "Gender": "Male",
            "Blood Type": "O+",
            "Medical Condition": "Asthma",
            "Date of Admission": datetime.date(2024, 5, 10),
            "Discharge Date": datetime.date(2024, 5, 12),
            "Billing Amount": 500.0,
        },
        {
            "Name": "",
            "Age": 28,
            "Gender": "Female",
            "Blood Type": "A+",
            "Medical Condition": "Diabetes",
            "Date of Admission": datetime.date(2024, 5, 15),
            "Discharge Date": datetime.date(2024, 5, 10),
            "Billing Amount": 0.0,
        },
    ]
    summary = analysis.summarise_data_quality(records)
    assert summary["total_records"] == 2
    assert summary["missing_field_counts"]["Name"] == 1
    assert summary["discharge_before_admission"] == 1
    assert summary["zero_billing_count"] == 1