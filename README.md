# TCG Statistics 

A collection of Python and R tools for exploring, analysing and visualising trading card game statistics, with a focus on Magic: The Gathering deck-building. 

The project combines data collection, database management, statistical
modelling and visualization to investigate how deck composition,
card distributions and game mechanics influence gameplay.

Originally focused on Magic: The Gathering, the project aims to provide
a flexible foundation for statistical analysis across different TCGs.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![R](https://img.shields.io/badge/R-4.3.1-276DC3?logo=r&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-Database-4479A1?logo=databricks&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
<!-- 
![Kubernetes](https://img.shields.io/badge/Kubernetes-1.37.1-326CE5?logo=kubernetes&logoColor=white)
![Google Docs AI](https://img.shields.io/badge/Google_Docs-Gemini_AI-4285F4?logo=googledocs&logoColor=white)
-->


> [!NOTE]
> This is a learning project, but the data is also used for another personal writing project.

##Contents

- [Overview](#overview)
- [Key-features](#Key-features)
- [Structure](#structure)
- [Data Sources](#data-sources)
- [Usage](#usage)
- [Technologies](#technologies)

---

## Overview


The purpose of this repository is to make the calculations and statistics I do for different TCGs publicly available. I write about these statistics to get a deeper understanding and also explore the vast data that exists in TCGs.

An example is looking at statistics on lands in hand with different land counts in the deck:

<img src="Plots/Chapter_4_4__exactALLland_plot__2026-07-27.png" alt="Chapter 4.4" width="500">

Example: Land distribution in opening hands 

This analysis explores how different land counts influence the probability distribution of opening hands. By comparing card counts in decks, we can see how changes in deck composition affect the likelihood of drawing a sufficient number of lands. Or really any type of card we <em>need</em>.

---


## Key-features

### Statistical Analysis
- Probability calculations for card distributions.
- Hypergeometric probability models.
- Monte Carlo simulations of deck configurations.
- Analysis of mana availability and land distributions.
- Statistical comparisons of different deck compositions.

### Data Collection and Management
- Automated card data collection using the Scryfall API.
- Structured data processing with Python.
- SQL-based storage and querying of card information.
- Database integration using PostgreSQL.

### Data Visualization
- Statistical plots generated with R and Python.
- Visualization of probability distributions.
- Comparison of different deck configurations.
- Exploration of statistical relationships between deck composition and gameplay.


## Structure

TCGStatistics/
│
├── AnaMTG/       # MTG-specific analysis
├── Data/         # Data used for analysis
├── Misc/         # Additional experiments and utilities
├── Plots/        # Generated visualisations
├── Scripts/      # Python and R scripts
│
└── README.md


The Repository is structured into Plots, Scripts, Data, and Other results.

Scripts are numbered according to their intended analytical sequence. This provides a reproducible workflow and makes it easier to follow the individual steps of an analysis.

Thus, I also try to make simpler scripts independently usable. But some of the processes I want to automate or explore require more dependencies. For example, since I make my stuff also available over Google Docs, I have some scripts here to help with this. To do this, I wrote a class to make it easier to deal with what the Google Docs API provides. To use these scripts, you also need the class file. 

Plots are also named by the chapter where they occur in my writing projects. If you come from one of these projects over here, that should make it easy to find any plot you are interested in. 

As I write more, I will also build and try out more. 

Requirements
- Python 3.11
- R 4.3.1

More complicated parts of the analyses may rely on data being readily available using SQL-databases. This is done so processes only need to gather the data from the web once, and then are able to continously refer to it.



## Data Sources

### Scryfall API

Magic: The Gathering card information is collected using
the [Scryfall API](https://scryfall.com/docs/api).

### Reproducibility

The statistical analyses are implemented using Python and R.

Where possible, scripts are designed to:
- Use explicitly defined input parameters.
- Generate reproducible outputs.
- Separate data collection from statistical analysis.
- Store generated plots and intermediate results.

Note that external API data and price information may change over time, which can influence subsequent analyses.

## Usage

### Running a Statistical Analysis

Individual scripts can be executed directly.

Example:

```bash
python Scripts/Python/011_example_plot_combinatorics_basics_lands_different_colored_decks/011_example_plot_combinatorics_basics_lands_different_colored_decks.py
```
### Database Integration

Database-dependent scripts require a configured PostgreSQL instance.

Databases are implemented using Docker and Kubernetes. 

Refer to the individual scripts for specific configuration requirements.

## Technologies

| Technology | Application |
|---|---|
| Python | Data collection, processing and automation |
| R | Statistical analysis and visualization |
| SQL | Database queries and data management |
| PostgreSQL | Relational database management |
| NumPy | Numerical calculations |
| SciPy | Statistical distributions and probability calculations |
| Pandas | Data manipulation |
| Git | Version control |
