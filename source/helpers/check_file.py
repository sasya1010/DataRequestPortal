import pandas as pd
import json
import csv
import sys

def parse_list(string_to_dict):
    values = string_to_dict.split(',')
    
    result = {}
    for value in values:
        result[value] = "str"
        
    return result
    
def check_files(files, string_columns, delimiter):
    if delimiter == "":
        delimiter = ","
    
    if string_columns:
        dtype = parse_list(string_columns)
    else:
        dtype = None
    
    for file in files:
        if file.type == "text/csv":
            dataframe = pd.read_csv(file, delimiter=delimiter, on_bad_lines='warn', chunksize=1000, dtype=dtype)
            dataframe = pd.concat(dataframe, ignore_index=True)
            size = dataframe.memory_usage(deep=True).sum()
            
        elif file.type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":
            dataframe = pd.read_excel(file, dtype=dtype)
            size = dataframe.memory_usage(deep=True).sum()
            
        elif file.type == "application/json":
            dataframe = json.loads(file.read().decode("utf-8"))
            size = sys.getsizeof(dataframe)
            
        else:
            return None, None, None, None, None
        
        return dataframe, file.type, file.name, size
    


