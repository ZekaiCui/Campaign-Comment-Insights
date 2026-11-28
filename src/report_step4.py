from sqlalchemy import func, select, create_engine
from sqlalchemy.orm import Session
from lists import Product, Campaign, Post, Comment, SideEffectFDA, LLMResult
from pathlib import Path
from jinja2 import Template

def report_func():
    #prepare joined lists
    #campaign sentiment list
    campaign_sentiments = (
        select(
            Campaign.campaign_name,
            LLMResult.sentiment,
            func.count(LLMResult.comment_id).label("comment_count") #count main key to avoid null value
        ).join(Post).join(Comment).join(LLMResult).group_by(Campaign.campaign_name, LLMResult.sentiment)
    )

    #product side effect fda
    side_effects_fda = (
        select(
            Product.product_name,
            SideEffectFDA.symptom_name,
            SideEffectFDA.count.label("case_count")
        ).join(SideEffectFDA)
    )

    #side effect comment count for each product
    side_effect_comments_count = (
        select(
            Product.product_name,
            func.count(LLMResult.comment_id).label("side_effect_comment_count")
        ).join(Campaign).join(Post).join(Comment).join(LLMResult).where(LLMResult.topic == "side_effect").group_by(Product.product_name)
    )

    #need human review list
    need_human_reviews = (
        select(
            LLMResult.comment_id.label("flagged_comment_id"),
            Post.post_id,
            Campaign.campaign_name,
            Product.product_name
        ).select_from(LLMResult).join(Comment).join(Post).join(Campaign).join(Product).where(LLMResult.side_effect_flag == True)
    )

    #turn SQL list into list compatible to be used outside sqlalchemy
    engine = create_engine("sqlite:///case.db")
    with Session(engine) as session:
        campaign_sentiments_instance = session.execute(campaign_sentiments).all() #able the tuples to move freely to form this new list
        side_effects_fda_instance = session.execute(side_effects_fda).all()
        side_effect_comments_count_instance = session.execute(side_effect_comments_count).all()
        need_human_reviews_instance = session.execute(need_human_reviews).all()

    #create html framework
    framework = """
    <!DOCTYPE html>
    <html lang="en">
    <head><meta charset="utf-8"><title>Report</title></head>
    <body>
        <h3>campaign sentiments</h3>
        <table>
            <tr><th>campaign name</th><th>sentiment</th><th>count</th></tr>
            {% for item in campaign_sentiments_instance %}
            <tr><td>{{ item.campaign_name }}</td><td>{{ item.sentiment }}</td><td>{{ item.comment_count }}</td></tr>
            {% endfor %}
        </table>

        <h3>product side effect fda</h3>
        <table>
            <tr><th>product name</th><th>side effect</th><th>case count</th></tr>
            {% for item in side_effects_fda_instance %}
            <tr><td>{{ item.product_name }}</td><td>{{ item.symptom_name }}</td><td>{{ item.case_count }}</td></tr>
            {% endfor %}
        </table>

        <h3>side effect comment count for each product</h3>
        <table>
            <tr><th>product name</th><th>side effect comment count</th></tr>
            {% for item in side_effect_comments_count_instance %}
            <tr><td>{{ item.product_name }}</td><td>{{ item.side_effect_comment_count }}</td></tr>
            {% endfor %}
        </table>

        <h3>need human review</h3>
        <table>
        <tr><th>flagged comment id</th><th>post id</th><th>campaign name</th><th>product name</th></tr>
        {% for item in need_human_reviews_instance %}
        <tr><td>{{ item.flagged_comment_id }}</td><td>{{ item.post_id }}</td><td>{{ item.campaign_name }}</td><td>{{ item.product_name }}</td></tr>
        {% endfor %}
        </table>
    </body>
    </html>
    """

    #fill the html framework with data
    rendered = Template(framework).render(
        campaign_sentiments_instance = campaign_sentiments_instance,
        side_effects_fda_instance = side_effects_fda_instance,
        side_effect_comments_count_instance = side_effect_comments_count_instance,
        need_human_reviews_instance = need_human_reviews_instance
    )
    storage_path = Path(__file__).resolve().parent.parent/"output"/"Report.html"
    Path(storage_path).write_text(rendered, encoding="utf-8")

if __name__ == "__main__":
    report_func()