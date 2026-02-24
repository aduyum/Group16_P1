# Project 1: Measuring Software Energy Consumption
**Group 16:** Arda Duyum, Caio Miranda Haschelevici, Ion Tulei, Radu Andrei Vasile

## Overview
This artifact contains the scripts and data used to quantify the "hidden" energy cost of online advertising. We conducted a comparative study across three distinct types of websites to measure the impact of AdBlockers (specifically uBlock Origin Lite) on system energy consumption:
- **Tech Blog / Editorial:** Lifehacker (`lifehacker.com`)
- **Multimedia News Portal:** Daily Mail (`dailymail.co.uk`)
- **E-commerce:** Amazon (`amazon.com`)

## Folder Structure
- `/data`: Contains 120 raw CSV outputs from EnergiBridge (3 sites x 20 Clean, 20 Adblock).
- `/scripts`: Automation scripts (Bash/Python).
- `/plots`: Generated visualizations (Grouped boxplots and stacked Power-over-time series grids).
- `requirements.txt`: Python dependencies for Selenium and Data Analysis.

## Environment & Hardware
- **Device:** Dell XPS 13
- **CPU:** Intel(R) Core(TM) i7-8550U @ 1.80GHz (Kaby Lake R)
- **RAM:** 16GB
- **OS:** Ubuntu 24.04 LTS
- **Browser:** Google Chrome (Latest)
- **Extension:** uBlock Origin Lite (Manifest V3)
- **Measurement Tool:** EnergiBridge (polling Intel RAPL counters via Linux MSR)

## Dependencies
- **EnergiBridge:** This study uses [EnergiBridge](https://github.com/tdurieux/EnergiBridge) to collect RAPL data. 
- **Drivers:** Requires `msr-tools` and `sudo` access to read Intel MSR registers.

## How to Obtain & Install Tools

### EnergiBridge
- Clone from GitHub: [EnergiBridge](https://github.com/tdurieux/EnergiBridge)
- Install dependencies and build:
  ```bash
  git clone https://github.com/tdurieux/EnergiBridge.git
  cd EnergiBridge
  pip install -r requirements.txt
  python setup.py install
  ```

### msr-tools
- Install via apt (Ubuntu):
  ```bash
  sudo apt update
  sudo apt install msr-tools
  ```
- For other Linux distros, see [msr-tools GitHub](https://github.com/01org/msr-tools).

> **Note:** EnergiBridge and msr-tools require Linux. Windows is not supported for energy measurement. Scripts and analysis can be run on Windows, but measurement must be performed on Linux (e.g., Ubuntu).

## How to Reproduce
1. **Environment Setup:** 
   Create a virtual environment and install dependencies:
   `python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`
   
2. **Chrome Profile Setup:** 
   The Adblock experiment requires a persistent Chrome profile located at `profiles/adblock` with the uBlock Origin Lite extension manually installed.
   - Create a new Chrome profile:
     1. Open Chrome and go to Settings > Profiles > Add new profile.
     2. Name it "adblock" and set the profile path to `profiles/adblock`.
   - Install uBlock Origin Lite:
     1. Go to the [Chrome Web Store](https://chromewebstore.google.com/detail/ublock-origin-lite/ddkjiahejlhfcafbddmgiahcphecmpfh).
     2. Add the extension to the "adblock" profile.
   - (Optional) Use a script to launch Chrome with the correct profile:
     ```bash
     google-chrome --profile-directory="adblock"
     ```

3. **Execution:** 
   Navigate to the scripts directory and run the automated study (Warning: this will take around 2 hours to loop 120 times):
   `cd scripts && ./run_study.sh`
   
4. **Analysis:** 
   To process the raw data in `/data` and regenerate the plots in `/plots`:
   `python3 analyze_results.py`

## Expected Output
After running the analysis, you should find the following files in `/plots`:
- `energy_boxplot.png`: Grouped boxplots of energy consumption
- `power_over_time.png`: Stacked power-over-time series grids
- `summary_stats.csv`: Summary statistics of the experiment
