from sqlalchemy import String, ForeignKey, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from datetime import date, datetime

class Base(DeclarativeBase):
    pass

#product list
class Product(Base):
    __tablename__ = "products"
    product_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    product_name: Mapped[str] = mapped_column(String(255))
    category: Mapped[str] = mapped_column(String(255))
    form: Mapped[str] = mapped_column(String(255))
    active_ingredient: Mapped[str] = mapped_column(String(255))
    launch_date: Mapped[date] = mapped_column()

    #foreign key relation
    campaign: Mapped[list["Campaign"]] = relationship(back_populates="product")
    side_effect_fda: Mapped[list["SideEffectFDA"]] = relationship(back_populates="product")

#campaign list
class Campaign(Base):
    __tablename__ = "campaigns"
    campaign_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    product_id: Mapped[str] = mapped_column(ForeignKey("products.product_id"))
    campaign_name: Mapped[str] = mapped_column(String(255))
    start_date: Mapped[date] = mapped_column()
    end_date: Mapped[date] = mapped_column()
    budget_eur: Mapped[int] = mapped_column()
    target_age: Mapped[str] = mapped_column(String(255))
    
    #foreign key relation
    product: Mapped[list["Product"]] = relationship(back_populates="campaign")
    post: Mapped[list["Post"]] = relationship(back_populates="campaign")

#post list
class Post(Base):
    __tablename__ = "posts"
    post_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    campaign_id: Mapped[str] = mapped_column(ForeignKey("campaigns.campaign_id"))
    platform: Mapped[str] = mapped_column(String(255))
    published_at: Mapped[datetime] = mapped_column()
    impressions: Mapped[int | None] = mapped_column(nullable=True)
    likes: Mapped[int | None] = mapped_column(nullable=True)

    #foreign key relation
    campaign: Mapped[list["Campaign"]] = relationship(back_populates="post")
    comment: Mapped[list["Comment"]] = relationship(back_populates="post")

#comment list
class Comment(Base):
    __tablename__ = "comments"
    comment_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    post_id: Mapped[str | None] = mapped_column(ForeignKey("posts.post_id"), nullable=True)
    author_handle: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column()
    edited_at: Mapped[datetime | None] = mapped_column(nullable=True)
    comment_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    likes: Mapped[int | None] = mapped_column(nullable=True)

    #foreign key relation
    post: Mapped[list["Post"]] = relationship(back_populates="comment")
    LLM_result: Mapped[list["LLMResult"]] = relationship(back_populates="comment")

#side effect from fda list
class SideEffectFDA(Base):
    __tablename__ = "side_effects_fda"
    product_id: Mapped[str] = mapped_column(String(50), ForeignKey("products.product_id"), primary_key=True)
    symptom_name: Mapped[str] = mapped_column(String(255), primary_key=True)
    count: Mapped[int] = mapped_column()

    product: Mapped[list["Product"]] = relationship(back_populates="side_effect_fda")

#LLM analysis result
class LLMResult(Base):
    __tablename__ = "LLM_results"
    comment_id: Mapped[str] = mapped_column(String(50), ForeignKey("comments.comment_id"), primary_key=True)
    comment_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    topic: Mapped[str] = mapped_column(String(255))
    sentiment: Mapped[str] = mapped_column(String(255))
    side_effect_flag: Mapped[bool] = mapped_column()
    reason: Mapped[str] = mapped_column(Text)

    comment: Mapped[list["Comment"]] = relationship(back_populates="LLM_result")
