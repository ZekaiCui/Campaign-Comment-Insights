from google import genai
from google.genai import types, errors
import json
from pydantic import BaseModel
from sqlalchemy import create_engine, select, or_
from sqlalchemy.orm import Session
from lists import Base, Comment, LLMResult
from pathlib import Path
import time
import pandas

#define format of returning json data, and it will be intelligently filled by LLM
class CommentAnalysis(BaseModel): #a tuple
    comment_id: str
    topic: str
    sentiment: str
    side_effect_flag: bool
    reason: str

class Batch(BaseModel): #a list
    comment_analysis: list[CommentAnalysis]

def LLM_func():
#extract comment list
    engine = create_engine("sqlite:///case.db")

    #compare updated comment list and older llmresult list to check new comments and edited comments
    with Session(engine) as session:
        compare_list = select(Comment).outerjoin(LLMResult, Comment.comment_id == LLMResult.comment_id).where(or_(LLMResult.comment_id == None, Comment.comment_text != LLMResult.comment_text))
        compare_list_instance = session.scalars(compare_list).all()

    #turn sqlalchemy object into the form compatible to json.dumps() and concise content
    data = []
    for item in compare_list_instance:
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
                time.sleep(1)

        #import data to lists
        Base.metadata.create_all(engine)

        with Session(engine) as session:
            for j in range(0, len(response.parsed.comment_analysis), 1):
                LLM_result_obj = LLMResult(
                    comment_id = response.parsed.comment_analysis[j].comment_id,
                    comment_text = batch[j]["comment_text"],
                    topic = response.parsed.comment_analysis[j].topic,
                    sentiment = response.parsed.comment_analysis[j].sentiment,
                    side_effect_flag = response.parsed.comment_analysis[j].side_effect_flag,
                    reason = response.parsed.comment_analysis[j].reason
                )
                session.merge(LLM_result_obj)
                
            session.commit()

        print(f"Progress: {i} / {len(data)}")

        time.sleep(1) #restrict transmitting speed

    storage_path = Path(__file__).resolve().parent.parent/"output"/"classified_comments.csv"
    updated_LLM_results = select(LLMResult)
    read_data = pandas.read_sql(updated_LLM_results, con=engine)
    read_data.to_csv(storage_path, index=False, encoding="utf-8-sig")

if __name__ == "__main__":
    LLM_func()