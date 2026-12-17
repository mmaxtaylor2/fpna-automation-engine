# FP&A Automation Engine

Automates the monthly FP&A close workflow by ingesting actuals and budget data, running a full variance analysis across all P&L line items, and using generative AI to produce executive-ready management commentary — reducing 6-8 hours of monthly reporting work to a single workflow.

## What It Does
- Computes dollar and percentage variances across Revenue, COGS, Gross Profit, S&M, R&D, G&A, Total OpEx, and EBITDA
- Applies favorable/unfavorable FP&A logic automatically based on metric type
- Identifies the top 3 variance drivers by absolute dollar impact
- Generates management commentary using Claude AI structured for monthly business review decks
- Exports full variance report and summary metrics as CSV

## Results at a Glance

![EBITDA variance by P&L line](assets/ebitda_bridge_by_line.svg)

- On the sample data, Jan–Apr EBITDA came in **$58K below budget**
- A **$43K revenue shortfall** and **$21K of S&M overspend** drove the miss, partly offset by $13K of COGS savings

## Why It Matters
FP&A teams spend the first week of every month doing the same manual work — pulling actuals, comparing to budget, building variance tables, then writing commentary explaining what happened. This tool automates that entire workflow. Drop in two files and in under 60 seconds you have a complete variance analysis and a draft management commentary paragraph ready for the CFO deck.

## Tech Stack
Python • Streamlit • Pandas • Plotly • Anthropic API (Claude)

## How to Run
git clone https://github.com/mmaxtaylor2/fpna-automation-engine
cd fpna-automation-engine
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here
streamlit run app.py

## Sample Data
Sample actuals and budget CSVs are included in /sample_data — click Load Sample Data in the app to try it without uploading anything.

## Skills
FP&A • Variance Analysis • Driver Identification • AI-Powered Commentary • Python • Streamlit • Pandas • Plotly • Generative AI • Workflow Automation
