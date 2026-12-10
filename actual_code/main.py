from gui import create_main_window, add_main_components
import analysis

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