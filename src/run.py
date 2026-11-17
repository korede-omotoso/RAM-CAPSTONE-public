import Read
import SPICE


FILE_NAME_TO_RUN = "AC_Circuit_P69"



netlist,library_of_nodes,setup_parameters, components_to_remember, non_linear_components = Read.reading_file(f"inputs/{FILE_NAME_TO_RUN}.sp")
print(library_of_nodes)
matrices, library_of_nodes = SPICE.make_matrix(netlist,library_of_nodes, components_to_remember,non_linear_components )

SPICE.data_calculation(matrices[0],matrices[1],matrices[2],setup_parameters,library_of_nodes,non_linear_components,f"outputs/{FILE_NAME_TO_RUN}.csv",components_to_remember)