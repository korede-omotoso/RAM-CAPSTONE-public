import Read
import SPICE

# I need a a 

netlist,library_of_nodes,setup_parameters, components_to_remember = Read.reading_file("inputs/AC_Circuit_P69.sp")
print(library_of_nodes)
matrices, library_of_nodes = SPICE.make_matrix(netlist,library_of_nodes, components_to_remember )

SPICE.data_calculation(matrices[0],matrices[1],matrices[2],setup_parameters,library_of_nodes,"outputs/AC_Circuit_P69.csv")