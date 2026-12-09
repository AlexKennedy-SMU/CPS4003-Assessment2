Traceback (most recent call last):
  File "c:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\main.py", line 11, in <module>
    open_csv(csv)
    ~~~~~~~~^^^^^
  File "c:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\main.py", line 4, in open_csv
    with open(csv, r) as csvfile:
                   ^
NameError: name 'r' is not defined

Fix: added double quotes "" around r

Traceback (most recent call last):
  File "c:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\main.py", line 11, in <module>
    open_csv(csv)
    ~~~~~~~~^^^^^
  File "c:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\main.py", line 5, in open_csv
    csvreader = csv.reader(csvfile)
                ^^^^^^^^^^
AttributeError: 'str' object has no attribute 'reader'

Fix: changed parameter name "csv" to "filename" and changed variable name "csv" to "csvfile"

Traceback (most recent call last):
  File "c:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\main.py", line 11, in <module>
    open_csv(csvfile)
    ~~~~~~~~^^^^^^^^^
  File "c:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\main.py", line 6, in open_csv
    for row in csvreader:
               ^^^^^^^^^
  File "<frozen codecs>", line 325, in decode
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xa3 in position 265: invalid start byte

Fix: change default "utf-8" encoding of open() function to "latin-1"

Problem: I used .capitalize() to fix the capitalisation of the "Name" column but it only capitalised the first letter of the first name and not the first letter of both names
Fix: change .capitalize() to .title()

Problem: Inconsistent titles, such as mr, ms, dr and variations, and name endings, such as jr, sr and md, remain in the patient name dataset which will break analysis and search code later on
Fix: use the re library to remove the titles and suffixes

Using pytest to test function name_fix()
current function code:
def name_fix(name):
    regex_pattern_prefix = r"^(Mr|Mrs|Ms|Dr|Miss)\.?\s+"
    regex_pattern_suffix = r",?\s+(DDS|MD|PhD|Jr|Sr)$"
    name_fixed_prefix = re.sub(regex_pattern_prefix, "", name, flags=re.IGNORECASE)
    name_fixed_suffix = re.sub(regex_pattern_suffix, "", name_fixed_prefix, flags=re.IGNORECASE)
    print(f'half fixed name: {name_fixed_prefix}')
    print(f'fully fixed name: {name_fixed_suffix}')

test code:
@pytest.mark.parametrize("name, expected", [
    ("dR. JoHn SmiTH, MMd", "John Smith"),
    ("jACqUeLINE jORdaN", "Jacqueline Jordan"),
    ("DR. LaUreN ClaRk DDs","Lauren Clark"),
    ("   robiN   coX   ","Robin Cox"),
    ("ms. Jane Doe","Jane Doe"),
    ("", ""),
])
def test_name_fix(name, expected):
    assert name_fix(name) == expected

test 1
========================== short test summary info ==========================
FAILED main.py::test_name_fix[dR. JoHn SmiTH, Md-John Smith] - AssertionError: assert None == 'John Smith'
FAILED main.py::test_name_fix[jACqUeLINE jORdaN-Jacqueline Jordan] - AssertionError: assert None == 'Jacqueline Jordan'
FAILED main.py::test_name_fix[DR. LaUreN ClaRk DDs-Lauren Clark] - AssertionError: assert None == 'Lauren Clark'
FAILED main.py::test_name_fix[   robiN   coX   -Robin Cox] - AssertionError: assert None == 'Robin Cox'
FAILED main.py::test_name_fix[ms. Jane Doe-Jane Doe] - AssertionError: assert None == 'Jane Doe'
FAILED main.py::test_name_fix[-] - AssertionError: assert None == ''
============================= 6 failed in 0.12s =============================

problem: function doesnt return anything
fix: added "return name_fixed_suffix" to end of function

test 2
========================== short test summary info ==========================
FAILED main.py::test_name_fix[dR. JoHn SmiTH, Md-John Smith] - AssertionError: assert 'JoHn SmiTH' == 'John Smith'
FAILED main.py::test_name_fix[jACqUeLINE jORdaN-Jacqueline Jordan] - AssertionError: assert 'jACqUeLINE jORdaN' == 'Jacqueline Jordan'
FAILED main.py::test_name_fix[DR. LaUreN ClaRk DDs-Lauren Clark] - AssertionError: assert 'LaUreN ClaRk' == 'Lauren Clark'
FAILED main.py::test_name_fix[   robiN   coX   -Robin Cox] - AssertionError: assert '   robiN   coX   ' == 'Robin Cox'
======================== 4 failed, 2 passed in 0.15s ========================

problem: function doesnt fix excess whitespace
fix: used " ".join(name_fixed_suffix.split()) to remove whitespace

test 3
========================== short test summary info ==========================
FAILED main.py::test_name_fix[dR. JoHn SmiTH, Md-John Smith] - AssertionError: assert 'JoHn SmiTH' == 'John Smith'
FAILED main.py::test_name_fix[jACqUeLINE jORdaN-Jacqueline Jordan] - AssertionError: assert 'jACqUeLINE jORdaN' == 'Jacqueline Jordan'
FAILED main.py::test_name_fix[DR. LaUreN ClaRk DDs-Lauren Clark] - AssertionError: assert 'LaUreN ClaRk' == 'Lauren Clark'
FAILED main.py::test_name_fix[   robiN   coX   -Robin Cox] - AssertionError: assert 'robiN coX' == 'Robin Cox'
======================== 4 failed, 2 passed in 0.10s ========================

problem: function doesnt correct capitalisation
fix: moved capitalisation logic from open_csv() to name_fix() as it makes more sense for it to be in this function

============================ test session starts ============================
platform win32 -- Python 3.15.2, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2
collected 6 items                                                            

main.py ......                                                         [100%]

============================= 6 passed in 0.03s =============================

Decided to change regex regarding suffixes as realised that professional suffixes (md, dds, etc) wouldnt particularly matter for patients as it is more important to get the patients name correct than to preserve their titles. Suffixes like Jr and Sr are kept as they are used to differentiate between different people

moved the pytests to a dedicated testing python file to declutter main.py

Traceback (most recent call last):
  File "c:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\main.py", line 48, in <module>
    open_csv(csvfile)
    ~~~~~~~~^^^^^^^^^
  File "c:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\main.py", line 42, in open_csv
    row["Billing Amount"] = float(row["Billing Amount"].strip("£"))
                            ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
ValueError: could not convert string to float: '18,856.28'

Problem: trying to remove £ and commas from string to convert it into float but running into errors.
Fix: used replace() to remove the comma

A negative value was found in the "Billing Amount" column of the dataset. A decision was made to log the negative value and skip it since it would skew any analysis run on the dataset. A new file "data_cleaning_log" will be created and updated on each run of open_csv() file detailing what rows are skipped so any other rows with the same error are accounted for automatically

Decided to change the strip() in the "billing amount" column to replace() as strip() only removes from outer edges of string, so symbols like "-" can stop others from being stripped

Decided to standardise billing amounts to two decimal places to avoid floating point errors and to align more with standard financial practices

Moved file management functions to file_management.py in order to make program more readable
Started GUI development in gui.py

Created patient search function that can handle any data type in the dataset with case insensitive partial matching for string and exact for other data types

created a length of stay function that calculates the length of stay for each patient and appends it to the end of the record. Useful for implementing intermediate analysis

split calculate_numeric_statistics into two functions; calculate_numeric_list that generates a list of numeric values based on the dataset, and calculate_numeric_statistics that generates the statistics without first generating numeric_list. Did this in order to make calculation of averages for length of stay easier

Added statistic dropdown so user can decide what statistic they want

changed optionmenu to combobox because it looks nicer

added random color change to bars because it looks nicer

added basic search functionality
issue: for longer search results, data will push off the screen
fix: added a ttk.treeview with scrolling so all data can be seen

added billing by date calculator that appends billing per day for each record to end of record

added a column sort function to the search function
clicking on a column will sort the search results by either ascending or descending order
an arrow indicator was added to tell the direction
issue: when a user clicked on a column when a search hadnt been made, an arrow appeared and when a search was made it was the wrong direction for the sorting
fix: clear the arrow everytime a search is made and not apply arrows when a search hasnt been made

added ability to select data from searches and make visualisations with them

changed open_csv to give a more detailed log of opening file
added basic dataset information to title page of gui
started implementation of filter system

finished implementation of filter system
added button to display all records in search menu

built export function to csv
originally built in gui.py but moves to file_management.py as exporting is more file management

added record count to visualisation menu

started adding dataset summary window
finished adding dataset summary window

added protections against empty string dataset file names

wrote tests for most functions
(.venv) PS C:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\actual_code> python -m pytest tests.py
============================================================================================== test session starts ==============================================================================================
platform win32 -- Python 3.15.2, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\actual_code
collected 19 items                                                                                                                                                                                               

tests.py ...................                                                                                                                                                                               [100%]

============================================================================================== 19 passed in 0.10s ===============================================================================================

added more tests
(.venv) PS C:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\actual_code> python -m pytest tests.py
============================================================================================== test session starts ==============================================================================================
platform win32 -- Python 3.15.2, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\actual_code
collected 0 items / 1 error                                                                                                                                                                                      

==================================================================================================== ERRORS =====================================================================================================
___________________________________________________________________________________________ ERROR collecting tests.py ___________________________________________________________________________________________
In tests.py::test_convert_to_date_invalid_raises: function uses no argument 'bad date'
============================================================================================ short test summary info ============================================================================================
ERROR tests.py - Failed: In tests.py::test_convert_to_date_invalid_raises: function uses no argument 'bad date'
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
=============================================================================================== 1 error in 0.16s ================================================================================================
fix: changed "bad date" to "bad_date"


(.venv) PS C:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\actual_code> python -m pytest tests.py
============================================================================================== test session starts ==============================================================================================
platform win32 -- Python 3.15.2, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\light\Documents\GitHub Repos\CPS4003-Assessment2\actual_code
collected 28 items                                                                                                                                                                                               

tests.py .....................F......                                                                                                                                                                      [100%]

=================================================================================================== FAILURES ====================================================================================================
_________________________________________________________________________________ test_patient_search_numeric_and_missing_query _________________________________________________________________________________

sample_records = [{'Name': 'John Smith', 'Age': 45, 'Gender': 'Male', 'Blood Type': 'O+', ...}, {'Name': 'Jane Doe', 'Age': 30, 'Gender': 'Female', 'Blood Type': 'A-', ...}, {'Name': 'Alice Brown', 'Age': 60, 'Gender': 'Female', 'Blood Type': 'B+', ...}]

    def test_patient_search_numeric_and_missing_query(sample_records):
        age_hits = analysis.patient_search(sample_records, "45", "Age")
        assert len(age_hits) == 1
        assert age_hits[0]["Name"] == "John Smith"
    
        blank_hits = analysis.patient_search(sample_records, "45", "Age")
>       assert blank_hits == []
E       AssertionError: assert [{'Name': 'Jo...': 'O+', ...}] == []
E         
E         Left contains one more item: {'Name': 'John Smith', 'Age': 45, 'Gender': 'Male', 'Blood Type': 'O+', ...}
E         Use -v to get more diff

tests.py:194: AssertionError
============================================================================================ short test summary info ============================================================================================
FAILED tests.py::test_patient_search_numeric_and_missing_query - AssertionError: assert [{'Name': 'Jo...': 'O+', ...}] == []
========================================================================================= 1 failed, 27 passed in 0.17s ==========================================================================================
problem: I was running the same test twice and expecting it to give two different responses
fix: changed the text to correctly test what it is supposed to

problem: visualisations by admission month do not have months in order
fix: added a .sort() to the labels when admission month is the category