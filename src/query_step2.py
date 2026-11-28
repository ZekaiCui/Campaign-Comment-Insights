import requests
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from lists import Base, SideEffectFDA

def query_func():
    #API query
    url = "https://api.fda.gov/drug/event.json"

    query1 = {
        "search": 'patient.drug.openfda.substance_name: "DIPHENHYDRAMINE"',
        "count": "patient.reaction.reactionmeddrapt.exact",
        "limit": 10
    }

    response1 = requests.get(url, params=query1, timeout=10) #timeout to avoid network freeze

    #check request status
    response1.raise_for_status()

    data1 = response1.json()

    #read the structure of response
    #print(json.dumps(data1, indent=2))

    query2 = {
        "search": 'patient.drug.openfda.substance_name: "CALCIUM CARBONATE"',
        "count": "patient.reaction.reactionmeddrapt.exact",
        "limit": 10
    }

    response2 = requests.get(url, params=query2, timeout=10) #avoid network freeze

    #check request status
    response2.raise_for_status()

    data2 = response2.json()

    query3 = {
        "search": 'patient.drug.openfda.substance_name: "HYDROCORTISONE"',
        "count": "patient.reaction.reactionmeddrapt.exact",
        "limit": 10
    }

    response3 = requests.get(url, params=query3, timeout=10) #avoid network freeze

    #check request status
    response3.raise_for_status()

    data3 = response3.json()

    #import data to lists
    engine = create_engine("sqlite:///case.db")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        for item in data1.get("results", []):
            side_effect_fda_obj = SideEffectFDA(
                product_id = "P01",
                symptom_name = item.get("term"),
                count = item.get("count")
            )
            session.merge(side_effect_fda_obj)

        for item in data2.get("results", []):
            side_effect_fda_obj = SideEffectFDA(
                product_id = "P02",
                symptom_name = item.get("term"),
                count = item.get("count")
            )
            session.merge(side_effect_fda_obj)

        for item in data3.get("results", []):
            side_effect_fda_obj = SideEffectFDA(
                product_id = "P03",
                symptom_name = item.get("term"),
                count = item.get("count")
            )
            session.merge(side_effect_fda_obj)
        
        session.commit()

if __name__ == "__main__":
    query_func()