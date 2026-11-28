import os
import time
from pathlib import Path
from load_data_step1 import load_data_func
from query_step2 import query_func
from LLM_step3 import LLM_func
from report_step4 import report_func

working_directory = Path(__file__).resolve().parent.parent/"data"
#temporary processed folder list
finish = set()
#permanent processed folder list
name_list = Path(__file__).resolve().parent.parent/"processed_folder.txt"

#read names from permanent one and write in the temporary one
folder_names = name_list.read_text(encoding="utf-8").splitlines() #cut the text into lines
for folder_name in folder_names:
    if folder_name.strip() != "": #remove empty lines
        finish = set(folder_name.strip()) #write in temporary one

while True:
    for folder_name in sorted(os.listdir(working_directory)):
        full_path = os.path.join(working_directory, folder_name) #assemble full path information
        if os.path.isdir(full_path) and folder_name not in finish: #make sure the path is a folder and not in the name list
            print("new folder:", folder_name)
            load_data_func(folder_name)
            query_func()
            LLM_func()
            report_func()
            #add folder name in both name lists
            finish.add(folder_name)
            with name_list.open("a", encoding="utf-8") as save: #use "with" to automatically save change after closing file
                save.write(folder_name + "\n")
            print(folder_name, "has finished being processed.")

        time.sleep(1)