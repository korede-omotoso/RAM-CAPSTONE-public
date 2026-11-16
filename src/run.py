import Read
import SPICE

# I need a a 

netlist,library_of_nodes,setup_parameters, components_to_remember, non_linear_components = Read.reading_file("inputs/trans_resy_diode_sin.sp")
print(library_of_nodes)
matrices, library_of_nodes = SPICE.make_matrix(netlist,library_of_nodes, components_to_remember,non_linear_components )

SPICE.data_calculation(matrices[0],matrices[1],matrices[2],setup_parameters,library_of_nodes,non_linear_components,"outputs/trans_resy_diode_sin.csv",components_to_remember)