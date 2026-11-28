Steps to set up and run:

1.	Enter the root directory of this project and create a virtual environment by running `python -m venv .venv` in a terminal. After the environment is created, run `.venv\Scripts\activate` to activate it.

2.	Install all necessary libraries by running `pip install -r requirements.txt` in the terminal.

3.	Create a .env file and store your API key as `GEMINI_API_KEY=[Your key, when entering the key remove this bracket]`.

4.	Run src/watcher.py. After finishing, find report in folder "output".

Lists relationship
![alt text](<ER Diagram.png>)

Data Cleaning Notes

1. Mixed Date Formats (campaigns.csv)
	1. What I found: When loading campaigns.csv, the script crashed with a ValueError on "01.12.2025". Some dates used YYYY-MM-DD, while others used the German DD.MM.YYYY format.
	2. What I did: I parsed the date columns using pandas.to_datetime with format="mixed" and dayfirst=True, then turned them into standard Python date objects.
	3. Why: This stops database type errors and makes sure all dates follow the same format when sorting or filtering later.

2. Unix Timestamps Mixed with Normal Dates (comments.csv)
	1. What I found: Parsing created_at in comments.csv threw a DateParseError on 1772068860. That number is a Unix timestamp in seconds mixed into a column of regular date strings.
	2. What I did: I checked for pure digits using .str.isdigit(), parsed those rows separately with unit="s", and parsed the rest as normal date strings before putting them back together.
	3. Why: Using errors="coerce" would have wiped out valid timestamps as empty values. Separating them kept all the original comment times intact.

3. Different Time Zones in Timestamps (comments.csv)
	1. What I found: pandas gave a warning about mixed time zones when parsing the comment timestamps.
	2. What I did: I added utc=True to all timestamp parsing steps so every timestamp converts to UTC.
	3. Why: Having everything in one standard time zone avoids mistakes when comparing created_at and edited_at times in later deliveries.

4. Duplicate Campaign Row (campaigns.csv)
	1. What I found: Loading campaigns.csv failed with a UNIQUE constraint failed error because campaign C05 (Dermolyx Launch) appeared twice in the file.
	2. What I did: I dropped duplicate primary keys before loading.
	3. Why: This prevents duplicate rows from crashing the script.

5. Missing Leading Zero in Product ID (campaigns.csv)
	1. What I found: While checking the campaign rows, I noticed C07 had product_id written as "P1", while the products table and other campaigns used "P01".
	2. What I did: I stripped spaces, uppercased the IDs, and padded single-digit numbers with a leading zero so "P1" becomes "P01".
	3. Why: Otherwise, C07 would not link properly to P01, and its comments would be missed when grouping results by product.

6. Missing Numbers (NaN) in posts.csv
	1. What I found: Inserting posts.csv failed with NOT NULL constraint failed: posts.impressions because post PO0023 had a missing impressions value (nan).
	2. What I did: I allowed similar optional stats columns to be nullable in the database tables and converted NaN values to Python None before inserting.
	3. Why: SQLite does not accept pandas NaN values, and storing NULL instead of 0 avoids pulling down the real average impressions.
    
7. Inconsistent Platform Names and Abbreviations (posts.csv)
	1. What I found: Checking platform values in posts.csv showed mixed casing (YouTube: 17, youtube: 2, Facebook: 16, facebook: 1, TikTok: 16, tiktok: 3, Instagram: 14) along with short forms (FB: 2, Insta: 1, IG: 1).
	2. What I did: I used a dictionary map to clean known casing variants and abbreviations into standard names (YouTube, Facebook, TikTok, Instagram), and used .fillna() to keep any unknown platform names untouched.
	3. Why: Without this, the same platform gets split into multiple groups in reports, while .fillna() makes sure new platforms in future files do not get lost.

8. Invalid post_id (comments.csv)
	1. What I found: 25 comments reference non-existent post IDs (e.g., PO9682, PO9845), with some containing valid side-effect descriptions such as CM000276 (morning dry mouth).
	2. What I did: I made post_id nullable in the comments table and set missing IDs to NULL, preserving all 25 entries.
	3. Why: In pharmacovigilance, discarding potential adverse events due to missing parent posts creates an unacceptable safety risk; keeping them ensures LLM analysis captures all signals.

Bonus Task A

1.	Excellent safety threshold with zero missed reports
The model captured 100% of all instances involving actual adverse reactions (such as skin burns, constipation, or nausea). The only instances of misclassification were "false positives"—a conservative approach that prioritizes flagging potential issues over the risk of missing them—which aligns perfectly with the requirements of pharmacovigilance operations.

2.	Primary errors stem from "mixed sentiment" and "non-therapeutic evaluations"
The model demonstrates flawless accuracy in topic classification. Minor discrepancies between the model’s sentiment polarity assessments and human-labeled benchmarks occur only in complex sentences—such as those that begin with praise but shift to criticism—or in comments that focus solely on the visual quality of a video rather than the therapeutic efficacy.

Future Improvement Opportunity

1.  The expressions of platform names differ strongly. In following folders there may be unnormalized expressions that are not in the spelling correction list. There is a space to develop an algorithm to intelligently normalize expressions.

2.  Improve the efficiency and accuracy of the use of LLM

3.  Render `Report.html` better

4.  If new products are presented, it can also be automated queried.