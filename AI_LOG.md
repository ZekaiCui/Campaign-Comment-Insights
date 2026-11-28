1. AI Tools Used

    1. Development Assistance and Debugging: Google Gemini (used for troubleshooting errors, designing Jinja2 templates, and discussing system architecture).
    2. Automated Classification Model: Gemini 3.5 Flash-Lite.

2. Instances of AI Errors
    1. Over-engineering Requirements: While working on the web report for Task 5, the AI ​​suggested incorporating interactive bar charts using Plotly. Upon reviewing the project requirements, it was determined that only a simple, static data table was needed; the suggestion was discarded in favor of rendering a native HTML table using pure Jinja2.
    2. Infinite Loop in Incremental Comparison: In Task 6, the AI ​​suggested storing the text of comments—as paraphrased by the large language model—into historical snapshots. This caused "ghost differences" during incremental comparisons, as the model would inconsistently adjust leading/trailing spaces or punctuation, triggering repeated, redundant processing. This was corrected by storing the original input text instead.
    3. Oversight Regarding Missing Paths/Files: The initial framework provided by the AI ​​for the LLM-based analysis algorithm failed to account for scenarios where `products.csv` might be missing from an incremental package. This was resolved by adding conditional logic to process only those CSV files that are actually detected.