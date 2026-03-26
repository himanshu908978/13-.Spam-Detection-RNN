from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from model import inference

labels = ["HAM","SPAM"]
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins = ["*"],
    allow_headers = ["*"],
    allow_credentials = True,
    allow_methods = ["*"]
)
class input_text(BaseModel):
    user_input:str

@app.post("/spam-detect")
def detector(data:input_text):
    pred_class, conf = inference(data.user_input)
    conf = conf*100
    conf = round(conf,4)
    print("pred_class :- ",pred_class)
    return {
        "pred_class":labels[pred_class],
        "conf":conf
    }