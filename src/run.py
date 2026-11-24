import os
from pathlib import Path
import traceback # for debugging 
import Read
import SPICE
#import ploting # Only works when ran in terminal

SCRIPT_DIR = Path(__file__).resolve().parent
FOLDER_NAME = "IBM_test" 
only_one_file = "ibmpg1t" # write name of one file or keep empty to run the folder, if nothing happens you misspelled something

def runfile(folder_name, file_name):
    netlist, library_of_nodes, setup_parameters, components_to_remember, transient_comps, non_linear_components  = \
    Read.reading_file(SCRIPT_DIR / "inputs" / folder_name / f"{file_name}.sp")

    #print(library_of_nodes)
    
    matrices, library_of_nodes, non_linear_components = SPICE.make_matrix(
        netlist, library_of_nodes,
        components_to_remember,
        non_linear_components
        
        
    )

    out_path = SCRIPT_DIR / "outputs" / "OURSPICE" / folder_name / f"{file_name}.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)   # create dirs if missing

    analysis_type = SPICE.data_calculation(
        matrices[0], matrices[1], matrices[2],
        setup_parameters, library_of_nodes,
        non_linear_components,
        str(out_path),
        components_to_remember,
        transient_comps
    )
    return analysis_type


FOLDER_PATH = SCRIPT_DIR / "inputs" / FOLDER_NAME
analysis_type = ""
if not FOLDER_PATH.is_dir():
    raise SystemExit(f"Input folder not found: {FOLDER_PATH}\n(CWD was {os.getcwd()})")
file_counter = 0
files_ran = 0
for entry in os.scandir(FOLDER_PATH):
    file_counter += 1
    if entry.is_file() and entry.name.endswith(f"{only_one_file}.sp"):
        #try: 
        files_ran += 1
        analysis_type = runfile(FOLDER_NAME, Path(entry.name).stem)
        #except Exception as e:
           #print(f"Broke on file: {entry.name}")
           #traceback.print_exc() 
           #continue
#if len(only_one_file) != 0:
    #ploting.plot_spice_results(SCRIPT_DIR / "outputs" / "OURSPICE" / FOLDER_NAME / f"{only_one_file}.csv", analysis_type)
if files_ran == 1:
    print(f"the ran file was {only_one_file}")
print(f"In folder {FOLDER_NAME}, their are {file_counter} files and {files_ran} ran")
#  The try except is to skip files while debugging 