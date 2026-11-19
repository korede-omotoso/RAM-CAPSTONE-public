import os
from pathlib import Path
import traceback
import Read
import SPICE

SCRIPT_DIR = Path(__file__).resolve().parent


def runfile(folder_name, file_name):
    netlist, library_of_nodes, setup_parameters, components_to_remember, non_linear_components = \
        Read.reading_file(SCRIPT_DIR / "inputs" / folder_name / f"{file_name}.sp")

    print(library_of_nodes)

    matrices, library_of_nodes = SPICE.make_matrix(
        netlist, library_of_nodes,
        components_to_remember,
        non_linear_components
    )

    out_path = SCRIPT_DIR / "outputs" / "OURSPICE" / folder_name / f"{file_name}.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)   # create dirs if missing

    SPICE.data_calculation(
        matrices[0], matrices[1], matrices[2],
        setup_parameters, library_of_nodes,
        non_linear_components,
        str(out_path),
        components_to_remember,
    )


FOLDER_NAME = "DC_test" 
# write name of file or keep empty for folder if nothing happens you wrote it wrong
only_one_file ="DC_mutual_test" 
FOLDER_PATH = SCRIPT_DIR / "inputs" / FOLDER_NAME

if not FOLDER_PATH.is_dir():
    raise SystemExit(f"Input folder not found: {FOLDER_PATH}\n(CWD was {os.getcwd()})")

for entry in os.scandir(FOLDER_PATH):
    if entry.is_file() and entry.name.endswith(f"{only_one_file}.sp"):
        #try: 
        runfile(FOLDER_NAME, Path(entry.name).stem)
        # except Exception as e:
        #    traceback.print_exc() 
        #    continue
#  The try except is to skip files while debugging 