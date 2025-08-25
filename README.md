# HFSS Simulation Agent Project using PyAEDT and MCP Tools

## Overview

This project provides a comprehensive framework for automating electromagnetic simulations in ANSYS HFSS using PyAEDT, enhanced with Model Context Protocol (MCP) tools for intelligent API searching, example retrieval, and antenna design theory guidance. The project includes a collection of simulation examples, MCP servers, and templates for creating robust HFSS automation scripts. Connect these mcp tools to cline or any other ai agent and write proper prompt(markdown files in .clinerules) for the agent, then you can ask agent to do anything in ansys hfss. You can find more info about this project in presentation. Contact us: bondingelectron@qq.com

## Project Structure

```
project/
├── code_base/                          # Directory containing various simulation examples
│   ├── microstrip_patch_antenna/       # Microstrip patch antenna simulation
│   ├── half-wave dipole antenna/       # Half-wave dipole antenna simulation
│   ├── bowtie_antenna/                 # Bowtie antenna design examples
│   ├── classic_microstrip_patch_antenna/ # Classic microstrip patch antenna with optimization
│   ├── cylinder_sim_01/                # Cylinder simulation example
│   ├── optimetrics setups/             # Optimetrics setup examples
│   ├── BUAA_modeling/                  # BUAA modeling examples
│   ├── 3D component creation and reuse/ # 3D component examples
│   └── ...                             # Other simulation examples
├── pyaedt_api_info_mcp/                # MCP tools for PyAEDT API information searching
├── pyaedt_api_examples mcp/            # MCP tools for simulation examples searching
├── antenna_design_theory_mcp/          # MCP tools for antenna design theory guidance
├── read_aedt_file_mcp/                 # MCP tools for reading AEDT file contents
├── lucien_mcp/                         # Lucien MCP server for communication
├── mcp_file_tools/                     # General MCP file operation tools
├── script_template.md                   # Template for creating new simulation scripts
├── lumped_port_reference.md            # Reference for lumped port setup
├── presentation/                       # Presentation materials
└── README.md                           # This file
```

## MCP Tools Overview

This project includes several MCP servers that provide intelligent tools for HFSS simulation development:

### 1. PyAEDT API Info MCP
- **RAG_search_pyaedt_api**: Semantic search for PyAEDT API functions using natural language queries
- **keywords_search_pyaedt_api**: Keyword-based search for specific PyAEDT functions

### 2. PyAEDT API Examples MCP  
- **keywords_search_example**: Search for simulation examples by keywords
- **RAG_search_example**: Semantic search for simulation examples using natural language

### 3. Antenna Design Theory MCP
- **RAG_search**: Semantic search for antenna design theory and best practices

### 4. Read AEDT File MCP
- **inspect_aedt_file**: Read and inspect AEDT project file contents

### 5. Lucien MCP Server
- **communicate_with_lucien**: Interactive communication with Lucien assistant

## Examples

### 1. Microstrip Patch Antenna
Multiple implementations including:
- **Classic Microstrip Patch**: Basic 2.4GHz design with FR4 substrate
- **Optimized Microstrip Patch**: Advanced optimization with performance analysis
- **Circular Patch**: 2GHz circular patch antenna design

### 2. Bowtie Antenna
- 2GHz and 3GHz bowtie antenna designs
- Optimization and performance analysis
- Detailed simulation reports

### 3. Half-Wave Dipole Antenna
- Parametric dipole design using 3D components
- Radiation pattern analysis
- Cross-polarization studies

### 4. Cylinder and Airbox Simulations
- Basic geometry creation examples
- Air region definition techniques
- Project setup and management

### 5. Optimetrics Setups
Examples of various optimetrics analyses:
- Parametric analysis
- Sensitivity analysis  
- Optimization analysis
- DesignXplorer optimization
- Design of Experiments (DOE)

### 6. Advanced Components
- 3D component creation and reuse
- Ferrite circulator designs
- Frequency-selective surfaces
- Waveguide simulations

## Code Style & Guidelines

This project follows specific guidelines for creating and managing HFSS simulations:

1. **Script Generation**: All scripts are generated for HFSS auto-simulation using PyAEDT
2. **Template Usage**: Scripts are created using `script_template.md` as a guideline
3. **Error Handling**: Adequate error handling is added to scripts for self-debugging
4. **Folder Structure**: A new folder is created under the code_base directory for each new simulation demand
5. **Function Validation**: All functions used in scripts are examined with MCP tools and examples to avoid AttributeError
6. **Execution Method**: Scripts are run using `D:\Anaconda\envs\mcp_env\python.exe script-name.py`
7. **Result Reporting**: Simulation results are explained and reported to the user

## Template Structure

The `script_template.md` provides a comprehensive template for creating HFSS simulation scripts with the following components:

- Session initialization
- Model creation
- Boolean operations
- Boundary conditions setup
- Excitation setup
- Analysis setup
- Design validation
- Simulation execution
- Result extraction
- Batch simulation
- Project management
- Result visualization
- Resource release

## Usage

### Running Simulation Scripts
To run any simulation script:

```bash
D:\Anaconda\envs\mcp_env\python.exe script-name.py
```

### Using MCP Tools
The MCP servers can be used through the MCP protocol. Example usage:

1. **API Function Search**:
```python
# Search for PyAEDT API functions
result = use_mcp_tool(
    server_name="pyaedt_api_info_mcp",
    tool_name="RAG_search_pyaedt_api",
    arguments={"query": "create cylinder geometry", "top_k": 5}
)
```

2. **Example Search**:
```python
# Search for simulation examples
result = use_mcp_tool(
    server_name="pyaedt_api_examples mcp", 
    tool_name="RAG_search_example",
    arguments={"query": "microstrip patch antenna design", "top_k": 3}
)
```

3. **Antenna Theory Search**:
```python
# Search antenna design theory
result = use_mcp_tool(
    server_name="antenna_design_theory_mcp",
    tool_name="RAG_search", 
    arguments={"query": "patch antenna design principles", "top_k": 3}
)
```

### Setup Instructions

1. **Environment Setup**:
```bash
# Create and activate conda environment
conda create -n mcp_env python=3.9
conda activate mcp_env

# Install required packages
pip install pyaedt numpy pandas matplotlib scipy
```

2. **MCP Server Setup**:
Each MCP server directory contains a `configure.py` file that can be used to set up the server. You also need to add configure info in your agent mcp json file manually.
{
  "mcpServers": {
    "Search pyaedt_api_info mcp": {
      "autoApprove": [
        "",
        "RAG_search_pyaedt_api",
        "keywords_search_pyaedt_api"
      ],
      "disabled": false,
      "timeout": 600,
      "type": "stdio",
      "command": "absolute/path/to/your/python.exe",
      "args": [
        "absolute/path/to/project/pyaedt_api_info_mcp/configure_search_pyaedt_api_info_mcp.py"
      ]
    },
    "pyaedt_api_examples mcp": {
      "disabled": false,
      "timeout": 600,
      "type": "stdio",
      "command": "absolute/path/to/your/python.exe",
      "args": [
        "absolute/path/to/project/pyaedt_api_examples mcp/configure.py"
      ],
      "autoApprove": [
        "RAG_search_example",
        "keywords_search_example"
      ]
    },
    "antenna_design_theory_mcp": {
      "disabled": false,
      "timeout": 600,
      "type": "stdio",
      "command": "absolute/path/to/your/python.exe",
      "args": [
        "absolute/path/to/project/antenna_design_theory_mcp/configure.py"
      ],
      "autoApprove": [
        "RAG_search"
      ]
    },
    "read_aedt_file_mcp": {
      "disabled": false,
      "timeout": 600,
      "type": "stdio",
      "command": "absolute/path/to/your/python.exe",
      "args": [
        "absolute/path/to/project/read_aedt_file_mcp/configure.py"
      ],
      "autoApprove": [
        "inspect_aedt_file"
      ]
    },
    "Lucien_MCP_Server": {
      "disabled": false,
      "timeout": 1800,
      "type": "stdio",
      "command": "absolute/path/to/your/python.exe",
      "args": [
        "absolute/path/to/project/lucien_mcp/configure.py"
      ]
    }
  }
}

## Prerequisites

- **ANSYS Electronics Desktop (AEDT)**: 2023.1 or later with appropriate licenses
- **Python**: 3.7 or later (3.9 recommended)
- **PyAEDT Library**: Latest version compatible with your AEDT installation
- **Required Python Packages**:
  - numpy
  - pandas
  - matplotlib
  - scipy
  - MCP protocol libraries

## Development Workflow

1. **Function Research**: Use MCP tools to search for appropriate PyAEDT functions
2. **Example Reference**: Search existing examples for implementation patterns
3. **Theory Guidance**: Consult antenna design theory for best practices
4. **Script Development**: Follow the template in `script_template.md`
5. **Validation**: Test scripts with proper error handling
6. **Documentation**: Create README with simulation details and results

## Contributing

### Adding New Simulations
When contributing new simulation examples:

1. **Folder Structure**: Create a new folder under `code_base/` with a descriptive name
2. **Script Development**: Follow the template in `script_template.md`
3. **MCP Integration**: Use MCP tools for function validation and example reference
4. **Error Handling**: Implement robust error handling and logging
5. **Documentation**: Include a comprehensive README.md with:
   - Simulation objectives and parameters
   - Design specifications
   - Setup instructions
   - Expected results
   - Performance metrics

### MCP Server Development
For contributing to MCP servers:

1. **API Documentation**: Ensure proper API documentation extraction
2. **Vector Database**: Maintain updated vector embeddings for search functionality
3. **Tool Integration**: Follow MCP protocol standards for tool implementation
4. **Testing**: Include test cases for all MCP tools

### Code Standards
- Follow PEP 8 guidelines for Python code
- Use descriptive variable and function names
- Include docstrings for all functions and classes
- Add comments for complex logic sections
- Maintain consistent formatting throughout

## License

This project is intended for educational and research purposes. Please ensure you have appropriate licenses for ANSYS HFSS and PyAEDT when using these examples.

## Acknowledgments

- **ANSYS Inc.** for PyAEDT and HFSS software
- **Model Context Protocol** for the MCP framework
- **Open Source Community** for various libraries and tools used in this project

## Support

For questions or issues related to this project:
- Check existing examples in the `code_base/` directory
- Use MCP tools for API and example searches
- Refer to the template in `script_template.md` for script structure
- Consult antenna design theory through the MCP tools

## Version History

- **v1.0** (Current): Initial release with comprehensive MCP integration
  - Multiple antenna design examples
  - 5 MCP servers for intelligent assistance
  - Template-based script generation
  - Extensive documentation
