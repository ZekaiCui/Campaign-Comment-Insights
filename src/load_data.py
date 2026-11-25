from pathlib import Path
import pandas
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from lists import Base, Product, Campaign, Post, Comment

#create channel to database, and check the existence of the lists(no existence then create one)
engine = create_engine("sqlite:///case.db")
Base.metadata.create_all(engine)

#read CSV files
target_folder = Path(__file__).resolve().parent.parent/"data"/"delivery_1"
product_data = pandas.read_csv(target_folder/"products.csv")
campaign_data = pandas.read_csv(target_folder/"campaigns.csv")
post_data = pandas.read_csv(target_folder/"posts.csv")
comment_data = pandas.read_csv(target_folder/"comments.csv")

#open a session
with Session(engine) as session:
    #normalize ID, first remove blanks and then upper the letter, then fill digits in the same way
    product_data["product_id"] = product_data["product_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(2)}", regex=True)
    
    #remove repeating tuples
    product_data.drop_duplicates(subset="product_id")
    
    #date data form normalization
    product_data["launch_date"] = pandas.to_datetime(product_data["launch_date"], format="mixed", dayfirst=True)
    
    #import data to lists
    for tuple in product_data.itertuples(index=False): #import tuple by tuple
        product_obj = Product(
            product_id = tuple.product_id,
            product_name = tuple.product_name,
            category = tuple.category,
            form = tuple.form,
            active_ingredient = tuple.active_ingredient,
            launch_date = tuple.launch_date
        )
        session.merge(product_obj) #use "merge" instead of "add" to avoid repetition when editing

    campaign_data["campaign_id"] = campaign_data["campaign_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(2)}", regex=True)
    campaign_data["product_id"] = campaign_data["product_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(2)}", regex=True)
    
    campaign_data.drop_duplicates(subset="campaign_id")

    campaign_data["start_date"] = pandas.to_datetime(campaign_data["start_date"], format="mixed", dayfirst=True)
    campaign_data["end_date"] = pandas.to_datetime(campaign_data["end_date"], format="mixed", dayfirst=True)

    for tuple in campaign_data.itertuples(index=False):
        campaign_obj = Campaign(
            campaign_id = tuple.campaign_id,
            product_id = tuple.product_id,
            campaign_name = tuple.campaign_name,
            start_date = tuple.start_date,
            end_date = tuple.end_date,
            budget_eur = tuple.budget_eur,
            target_age = tuple.target_age
        )
        session.merge(campaign_obj)

    post_data["post_id"] = post_data["post_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(4)}", regex=True)
    post_data["campaign_id"] = post_data["campaign_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(2)}", regex=True)

    post_data.drop_duplicates(subset="post_id")

    #extract index of unix time stamps
    unix1 = post_data["published_at"].astype(str).str.isdigit()
    
    #normalization of unix and time zone
    post_data.loc[unix1, "published_at"] = pandas.to_datetime(post_data.loc[unix1, "published_at"].astype(float), unit="s", utc=True)
    
    #normalization of german formats and time zone
    post_data.loc[~unix1, "published_at"] = pandas.to_datetime(post_data.loc[~unix1, "published_at"], format="mixed", dayfirst=True, utc=True)

    #count the different expression amount
    #print(post_data["platform"].value_counts(dropna=True))
    
    spelling_correction = {
        "tiktok": "TikTok",
        "FB": "Facebook",
        "facebook": "Facebook",
        "youtube": "YouTube",
        "Insta": "Instagram",
        "IG": "Instagram"
    }
    
    #correct spelling
    normalized = post_data["platform"].map(spelling_correction).fillna(post_data["platform"])
    post_data.loc[normalized.index, "platform"] = normalized
    
    # -> extract valid post_id
    valid = set(post_data["post_id"])

    for tuple in post_data.itertuples(index=False):
        post_obj = Post(
            post_id = tuple.post_id,
            campaign_id = tuple.campaign_id,
            platform = tuple.platform,
            published_at = tuple.published_at,
            impressions = tuple.impressions,
            likes = tuple.likes
        )
        session.merge(post_obj)

    comment_data["comment_id"] = comment_data["comment_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(6)}", regex=True)
    comment_data["post_id"] = comment_data["post_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(4)}", regex=True)

    comment_data.drop_duplicates(subset="comment_id")

    unix2 = comment_data["created_at"].astype(str).str.isdigit()
    comment_data.loc[unix2, "created_at"] = pandas.to_datetime(comment_data.loc[unix2, "created_at"].astype(float), unit="s", utc=True)
    comment_data.loc[~unix2, "created_at"] = pandas.to_datetime(comment_data.loc[~unix2, "created_at"], format="mixed", dayfirst=True, utc=True)
    
    unix3 = comment_data["edited_at"].astype(str).str.isdigit()
    comment_data.loc[unix3, "edited_at"] = pandas.to_datetime(comment_data.loc[unix3, "edited_at"].astype(float), unit="s", utc=True)
    comment_data.loc[~unix3, "edited_at"] = pandas.to_datetime(comment_data.loc[~unix3, "edited_at"], format="mixed", dayfirst=True, utc=True)
    
    # -> extract invalid post_id index in comment.csv
    is_invalid = ~comment_data["post_id"].isin(valid)
    
    #print("invalid post_id amount:", is_invalid.sum())
    #print("invalid post_id:", comment_data.loc[is_invalid, "post_id"].unique())

    comment_data.loc[is_invalid, "post_id"] = None

    for tuple in comment_data.itertuples(index=False):
        comment_obj = Comment(
            comment_id = tuple.comment_id,
            post_id = tuple.post_id,
            author_handle = tuple.author_handle,
            created_at = tuple.created_at,
            edited_at = None if pandas.isna(tuple.edited_at) else tuple.edited_at,
            comment_text = tuple.comment_text,
            likes = tuple.likes
        )
        session.merge(comment_obj)

    #commit changes in the database
    session.commit()