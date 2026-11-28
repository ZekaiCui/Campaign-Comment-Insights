from pathlib import Path
import pandas
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from lists import Base, Product, Campaign, Post, Comment

def load_data_func(folder):
    #read CSV files
    target_folder = Path(__file__).resolve().parent.parent/"data"/folder

    #create channel to database, and check the existence of the lists(no existence then create one)
    engine = create_engine("sqlite:///case.db")
    Base.metadata.create_all(engine)

    if (target_folder/"products.csv").exists():
        product_data = pandas.read_csv(target_folder/"products.csv")
        #clean product data
        #normalize ID, first remove blanks and then upper the letter, then fill digits in the same way
        product_data["product_id"] = product_data["product_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(2)}", regex=True)
        #remove repeating tuples
        product_data.drop_duplicates(subset="product_id")
        #date data form normalization
        product_data["launch_date"] = pandas.to_datetime(product_data["launch_date"], format="mixed", dayfirst=True)

        with Session(engine) as session:
            #import data to lists
            for item in product_data.itertuples(index=False): #import tuple by tuple
                product_obj = Product(
                    product_id = item.product_id,
                    product_name = item.product_name,
                    category = item.category,
                    form = item.form,
                    active_ingredient = item.active_ingredient,
                    launch_date = item.launch_date
                )
                session.merge(product_obj) #use "merge" instead of "add" to avoid repetition when editing
            session.commit()
        
    if (target_folder/"campaigns.csv").exists():
        campaign_data = pandas.read_csv(target_folder/"campaigns.csv")
        #clean campaign data
        campaign_data["campaign_id"] = campaign_data["campaign_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(2)}", regex=True)
        campaign_data["product_id"] = campaign_data["product_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(2)}", regex=True)
        campaign_data.drop_duplicates(subset="campaign_id")
        campaign_data["start_date"] = pandas.to_datetime(campaign_data["start_date"], format="mixed", dayfirst=True)
        campaign_data["end_date"] = pandas.to_datetime(campaign_data["end_date"], format="mixed", dayfirst=True)

        with Session(engine) as session:
            for item in campaign_data.itertuples(index=False):
                campaign_obj = Campaign(
                    campaign_id = item.campaign_id,
                    product_id = item.product_id,
                    campaign_name = item.campaign_name,
                    start_date = item.start_date,
                    end_date = item.end_date,
                    budget_eur = item.budget_eur,
                    target_age = item.target_age
                )
                session.merge(campaign_obj)
            session.commit()

    if (target_folder/"posts.csv").exists():
        post_data = pandas.read_csv(target_folder/"posts.csv")
        #clean post data
        post_data["post_id"] = post_data["post_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(4)}", regex=True)
        post_data["campaign_id"] = post_data["campaign_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(2)}", regex=True)
        post_data.drop_duplicates(subset="post_id")
        #extract index of unix time stamps
        unix1 = post_data["published_at"].astype(str).str.isdigit()
        #normalization of unix and time zone
        post_data.loc[unix1, "published_at"] = pandas.to_datetime(post_data.loc[unix1, "published_at"].astype(float), unit="s", utc=True)
        #normalization of german formats and time zone
        post_data.loc[~unix1, "published_at"] = pandas.to_datetime(post_data.loc[~unix1, "published_at"], format="mixed", dayfirst=True, utc=True)
        #check unnormalized expression
        #platform_name_count = post_data["platform"].value_counts(dropna=False)
        #print(platform_name_count)
        #spelling correction strategy
        spelling_correction = {
            "tiktok": "TikTok",
            "FB": "Facebook",
            "facebook": "Facebook",
            "youtube": "YouTube",
            "YT": "YouTube",
            "Insta": "Instagram",
            "IG": "Instagram",
            "instagram": "Instagram"
        }
        #correct spelling
        normalized = post_data["platform"].map(spelling_correction).fillna(post_data["platform"])
        post_data.loc[normalized.index, "platform"] = normalized

        with Session(engine) as session:
            for item in post_data.itertuples(index=False):
                post_obj = Post(
                    post_id = item.post_id,
                    campaign_id = item.campaign_id,
                    platform = item.platform,
                    published_at = item.published_at,
                    impressions = item.impressions,
                    likes = item.likes
                )
                session.merge(post_obj)
            session.commit()

    if (target_folder/"comments.csv").exists():
        comment_data = pandas.read_csv(target_folder/"comments.csv")

        #clean comment data
        comment_data["comment_id"] = comment_data["comment_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(6)}", regex=True)
        comment_data["post_id"] = comment_data["post_id"].astype(str).str.strip().str.upper().str.replace(r"^([A-Z]+)(\d+)$", lambda m: f"{m.group(1)}{m.group(2).zfill(4)}", regex=True)
        comment_data.drop_duplicates(subset="comment_id")
        unix2 = comment_data["created_at"].astype(str).str.isdigit()
        comment_data.loc[unix2, "created_at"] = pandas.to_datetime(comment_data.loc[unix2, "created_at"].astype(float), unit="s", utc=True)
        comment_data.loc[~unix2, "created_at"] = pandas.to_datetime(comment_data.loc[~unix2, "created_at"], format="mixed", dayfirst=True, utc=True)
        comment_data["edited_at"] = comment_data["edited_at"].astype("object") #turn float into object to match datetime
        unix3 = comment_data["edited_at"].astype(str).str.isdigit()
        comment_data.loc[unix3, "edited_at"] = pandas.to_datetime(comment_data.loc[unix3, "edited_at"].astype(float), unit="s", utc=True)
        comment_data.loc[~unix3, "edited_at"] = pandas.to_datetime(comment_data.loc[~unix3, "edited_at"], format="mixed", dayfirst=True, utc=True)
            
        #In terms of new input, possibly there are new comments under old posts. Check all given post id in database instead of that only in new CSV document to avoid fake mismatch
        #turn post_id column into editable form for python and select valid post id from list instance
        valid_id_instance = set(session.scalars(select(Post.post_id)).all())
        is_invalid = ~comment_data["post_id"].isin(valid_id_instance)
        #remove invalid post id from comment
        comment_data.loc[is_invalid, "post_id"] = None

        with Session(engine) as session: 
            for item in comment_data.itertuples(index=False):
                comment_obj = Comment(
                    comment_id = item.comment_id,
                    post_id = item.post_id,
                    author_handle = item.author_handle,
                    created_at = item.created_at,
                    edited_at = None if pandas.isna(item.edited_at) else item.edited_at,
                    comment_text = item.comment_text,
                    likes = item.likes
                )
                session.merge(comment_obj)

            #commit changes in the database
            session.commit()

if __name__ == "__main__":
    load_data_func("delivery_2")