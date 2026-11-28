import os
from my_timer import elapsed 
from pathlib import Path
import traceback # for debugging 
import Read
import SPICE
import plot_results # Only works when ran in terminal

SCRIPT_DIR = Path(__file__).resolve().parent
FOLDER_NAME = "tran_test" # IBM_test, AC_test, DC_test, tran_test, OP_test
only_one_file = "tran_resy_diode_sin" # write name of one file or keep empty to run the folder, if nothing happens you misspelled something

def runfile(folder_name, file_name):
    start_time = elapsed()
    netlist, library_of_nodes, setup_parameters, components_to_remember, transient_comps, non_linear_components  = \
    Read.reading_file(SCRIPT_DIR / "inputs" / folder_name / f"{file_name}.sp")
    read_time = elapsed()
    print(f"Reading done at {(read_time - start_time):.3f} s ")

    #print(library_of_nodes)
    
    matrices  = SPICE.make_matrix(
        netlist, library_of_nodes,
        components_to_remember   
    )
    matrix_time = elapsed()
    print(f"Matrix built at {(matrix_time - read_time):.3f} s ")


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
    file_time = elapsed()
    print(f"File writen at {(file_time - matrix_time):.3f} s ")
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

        print(f"{entry.name} has been completed")
        print("=================================")
        #except Exception as e:
           #print(f"Broke on file: {entry.name}")
           #traceback.print_exc() 
           #continue
if files_ran == 1:
    plot_results.plot_spice_results(SCRIPT_DIR / "outputs" / "OURSPICE" / FOLDER_NAME / f"{only_one_file}.csv", analysis_type)

print(f"In folder {FOLDER_NAME}, their are {file_counter} files and {files_ran} ran")
#  The try except is to skip files while debugging 