# Project Guidelines




## Code Style & Patterns

-   Temperature = 0: you should have a stable and rule-abiding output
-   Communicate with lucien for detailed script writing plan
-   Generate script for hfss auto-simulation using pyaedt
-   Find out the exact way of using pyaedt in mcp tools and code_base folder
-   Use the right part of script_template.md as a template or guideline when writing python scripts, according to the request of user.
-   Add adequate error handling to the script, so that you can find the problem and correct the script yourself
-   Create a new folder under code_base folder everytime you receive a new simulation demand from user, and save the script in it
-   Examine all the functions used in the script with mcp tools and examples in code_base to avoid AttributeError
-   Run the script in this way: D:\Anaconda\envs\mcp_env\python.exe script-name.py
用PowerShell的分号分隔符来运行命令
-   Report and explain the results of simulation to user.
