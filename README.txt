============================================================
Food Delivery Dispatch System Simulation
============================================================

OVERVIEW
--------
This project simulates a food delivery dispatch system using a 
discrete-event simulation (DES) in Python. It models customer 
orders arriving randomly and being assigned to available drivers. 
The simulation measures performance metrics like average customer 
wait time, driver idle time, throughput, and driver utilization.

FEATURES
--------
- Simulates order arrivals using a Poisson process.
- Driver delivery times follow a normal distribution.
- Supports multiple scenarios:
  * Scenario 1: Baseline
  * Scenario 2: High Demand
  * Scenario 3: More Drivers
- Tracks metrics such as:
  * Average & maximum customer wait times
  * Average driver idle time
  * Total orders processed
  * Driver utilization
  * Maximum queue length
- Includes a demo simulation for small test runs.

REQUIREMENTS
------------
- Python 3.x
- No external libraries required
- Uses Python standard libraries: random, heapq, statistics, collections

HOW TO RUN
----------
1. Clone or download the repository
2. Open terminal/command prompt in the project folder
3. Run the simulation:
   python food_delivery_simulation.py
4. The program will:
   - Run all predefined scenarios
   - Print a comparative analysis table
   - Run a demo simulation with detailed output

SAMPLE OUTPUT
-------------
Scenario 1 (Baseline)
Orders Processed: 133
Average Customer Wait Time: 27.74 minutes
Average Driver Idle Time: 2.60 minutes
Driver Utilization: 92.21%

Scenario 2 (High Demand)
Orders Processed: 146
Average Customer Wait Time: 165.66 minutes
Average Driver Idle Time: 0.23 minutes
Driver Utilization: 99.89%

CONTRIBUTING
------------
- Fork the repository
- Create a new branch for your changes
- Commit your changes with descriptive messages
- Push to your fork and create a pull request

LICENSE
-------
This project is open-source and free to use.
