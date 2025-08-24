"""
Draw a Microstrip Line Example with Ports and Run Simulation

This tutorial shows how to use PyAEDT to draw a simple microstrip structure in HFSS,
place ports, define an analysis, mesh, run the simulation, and save the results.

Thorsten Baumheinrich, 2021/11/18
Updated for PyAEDT 2023.1 compatibility, 2025/08/22
"""

import logging
from pyaedt import Hfss
import pyaedt

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Set AEDT version
desktop_version = "2023.1"

# Non-graphical mode (set to False for graphical mode)
non_graphical = False

# Launch AEDT and HFSS
logger.info("Initializing HFSS with AEDT version %s", desktop_version)
try:
    with Hfss(specified_version=desktop_version, non_graphical=non_graphical, new_desktop_session=True) as hfss:
        # Define variables explicitly using set_variable
        logger.info("Defining design variables")
        hfss.set_variable("w_line", "2.7mm")
        hfss.set_variable("t_line", "0.035mm")
        hfss.set_variable("w_sub", "30mm")
        hfss.set_variable("l_sub", "30mm")
        hfss.set_variable("t_sub", "1.5mm")

        # Create a new project
        logger.info("Creating new project: my_pyaedt_microstrip")
        project = hfss.create_new_project("my_pyaedt_microstrip")
        if not project:
            raise RuntimeError("Failed to create project")

        # Build structure: substrate, microstrip line, and ground plane
        logger.info("Creating substrate box")
        box1 = hfss.modeler.create_box(
            origin=["-w_sub/2", "0mm", "-t_sub"],
            sizes=["w_sub", "l_sub", "t_sub"],
            name="substrate",
            material="FR4_epoxy"
        )
        if not box1:
            raise RuntimeError("Failed to create substrate box")
        box1.color = (255, 255, 204)

        logger.info("Creating microstrip line box")
        box2 = hfss.modeler.create_box(
            origin=["-w_line/2", "0mm", "0mm"],
            sizes=["w_line", "l_sub", "t_line"],
            name="line",
            material="copper"
        )
        if not box2:
            raise RuntimeError("Failed to create microstrip line box")

        logger.info("Creating ground plane box")
        box3 = hfss.modeler.create_box(
            origin=["-w_sub/2", "0mm", "-t_sub - t_line"],
            sizes=["w_sub", "l_sub", "t_line"],
            name="backside",
            material="copper"
        )
        if not box3:
            raise RuntimeError("Failed to create ground plane box")

        # Place lumped ports at the beginning and end of the microstrip line
        logger.info("Creating lumped ports")
        port1_integration_line = [["0mm", "0mm", "0mm"], ["0mm", "0mm", "-t_sub - t_line"]]
        port2_integration_line = [["0mm", "l_sub", "0mm"], ["0mm", "l_sub", "-t_sub - t_line"]]

        hfss.lumped_port(
            name="Port1",
            start_object="line",
            reference_object="backside",
            impedance=50,
            create_port_sheet=True,
            port_on_plane=True,
            integration_line=port1_integration_line,
            axisdir=hfss.AxisDir.YNeg
        )

        hfss.lumped_port(
            name="Port2",
            start_object="line",
            reference_object="backside",
            impedance=50,
            create_port_sheet=True,
            port_on_plane=True,
            integration_line=port2_integration_line,
            axisdir=hfss.AxisDir.YPos
        )

        # Define analysis setup and linear sweep
        logger.info("Creating analysis setup")
        setup1 = hfss.create_setup(name="my_hfss_run")
        if not setup1:
            raise RuntimeError("Failed to create setup")

        logger.info("Creating linear count sweep")
        linear_count_sweep = hfss.create_linear_count_sweep(
            setup="my_hfss_run",
            name="LinearCountSweep",
            units="GHz",
            start_frequency=0.01,
            stop_frequency=20,
            num_of_freq_points=201
        )
        if not linear_count_sweep:
            raise RuntimeError("Failed to create linear count sweep")

        # Run analysis on 4 cores
        logger.info("Running analysis")
        hfss.analyze_setup(name="my_hfss_run", cores=4)

        # Save project and results
        logger.info("Saving project")
        hfss.save_project()

except Exception as e:
    logger.error("Script execution failed: %s", str(e))
    raise