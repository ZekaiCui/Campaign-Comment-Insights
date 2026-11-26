from google import genai
from google.genai import types, errors
import json
from pydantic import BaseModel
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from lists import Base, Comment, LLMResult
from pathlib import Path
import time

#define format of returning json data
class CommentAnalysis(BaseModel):
    comment_id: str
    comment_text: str
    topic: str
    sentiment: str
    side_effect_flag: bool
    reason: str

class Batch(BaseModel):
    comment_analysis: list[CommentAnalysis]

#extract comment list
engine = create_engine("sqlite:///case.db")

with Session(engine) as session:
    list_class = select(Comment)
    list_instance = session.scalars(list_class).all()

#turn sqlalchemy object into the form compatible to json.dumps() and concise content
data = []
for item in list_instance:
    data.append({"comment_id": item.comment_id, "comment_text": item.comment_text})

#import and read prompt
prompt_path = Path(__file__).resolve().parent.parent/"prompt.txt"
prompt = prompt_path.read_text(encoding="utf-8")

#implement LLM to analyze list
client = genai.Client() #initialization, once is enough

#reduce communication and calculation load by setting batches
batch_size = 20
for i in range(0, len(data), batch_size):
    batch = data[i : i+20]

    #wait till network connection is normal again and continue analyzing
    while True:
        try:
            response = client.models.generate_content(
                model = "gemini-3.5-flash-lite",
                contents = f"analyze: \n {json.dumps(batch, ensure_ascii=False)}", #turn list information into json form, and let german letters be compatible
                config = types.GenerateContentConfig(
                    system_instruction = prompt,
                    response_mime_type = "application/json",
                    response_schema = Batch,
                    temperature = 0.1
                )
            )
            break
        except(errors.ServerError, errors.ClientError):
            time.sleep(5)

    #import data to lists
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        for item in response.parsed.comment_analysis:
            LLM_result_obj = LLMResult(
                comment_id = item.comment_id,
                comment_text = item.comment_text,
                topic = item.topic,
                sentiment = item.sentiment,
                side_effect_flag = item.side_effect_flag,
                reason = item.reason
            )
            session.merge(LLM_result_obj)

        session.commit()

    print(f"Progress: {i} / {len(data)}")

    time.sleep(5) #restrict transmitting speed