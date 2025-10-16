from fastapi import FastAPI,Query,Path, HTTPException
import json
from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal,Optional
from fastapi.responses import JSONResponse

app=FastAPI()

class Patient(BaseModel):
    id:Annotated[str,Field(...,description="Enter the unique id",example=['P001'])]
    name:Annotated[str,Field(...,description="Enter the Name of the patient",)]
    city:Annotated[str,Field(...,description="Enter the City of the patient",)]
    age:Annotated[int,Field(...,gt=0,lt=100,description="enter the age of the patient")]
    gender:Annotated[Literal["Male","Female","other"],Field(...,description="enter gender of the pateient")]
    height:Annotated[float,Field(...,gt=0,description="enter the hight of the patient in mtrs")]
    weight:Annotated[float,Field(...,gt=0,description="enter the Weight of the patient in kgs")]
    
    @computed_field
    @property
    def bmi(self)->float:
        bmi=round(self.weight/(self.height**2),2)
        return bmi
    
    
    @computed_field
    @property
    def verdic(self)->str:
        if self.bmi<18.5:
            return "Under weight"
        elif self.bmi<25:
            return "normal"
        else:
            return "Over weight"
    
    
#for upadete creating validation model
class updatemodel(BaseModel):
    
    name:Annotated[Optional[str],Field(default=None)]
    city:Annotated[Optional[str],Field(default=None)]
    age:Annotated[Optional[int],Field(default=None,gt=0)]
    gender:Annotated[Optional[Literal["Male","Female","other"]],Field(default=None)]
    height:Annotated[Optional[float],Field(default=None,gt=0)]
    weight:Annotated[Optional[float],Field(default=None,gt=0)]
    

    
    


def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)

    return data

def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)



@app.get('/')
def hello():
    return {"message":"Hello world"}
@app.get("/about")
def about():
    return{"message":"this page created for the testing"}


#perform sorting with the help of query patameter
@app.get("/view")
def view(sort_by:str=Query(...,description="Sort on the basis of height, weight or bmi"),order:str=Query('asc', description='sort in asc or desc order') ):
    valid_fields=['height','weight','bmi']
    if sort_by not in valid_fields:
       raise HTTPException(status_code=400,detail="invalid input enter from {valid_fields}")
    if order not in ["desc","asc"]:
        raise HTTPException(status_code=400,detail="invalid input enter asc or desc")
   
   
    data=load_data()
    sort_order = True if order=='desc' else False

    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data
  


#Path parameter
#for its descriptin or inhance the readablity use path parameter 



@app.get("/patient/{patient_id}")
def view_patient(patient_id:str=Path(...,description="enter the patient id",example="P001")):
    data=load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404,detail="Patient id not present in the database")



#create the post request

@app.post("/create")
def create_patient(patient:Patient):
    #load existing data
    data=load_data()
    #check new data is avilable or not
    if patient.id in data:
        raise HTTPException(status_code=400,detail="Patient Already Exist")
    #store into the existing json file
    #data is in python dict and patient coming data is a pydentic object 
    #convert pydantic obj into python dict
    data[patient.id]=patient.model_dump(exclude=["id"])
    save_data(data)
    #notifing the data is successfully stored, creating json response
    return JSONResponse(status_code=200,content={"message":"data stored sucessfully"})


@app.put("/edit/{patient_id}")
def upd(patient_id:str,patient_update:updatemodel):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail="patient not found")
    existing_info=data[patient_id]
    update_info=patient_update.model_dump(exclude_unset=True)
    for key,value in update_info.items():
        existing_info[key]=value
        
        
    #existing data do not have bmi and verdic value so we conver this into patient pydentic object which automatically add bmi and vedic
    #then convert it back to the dict then store into the json file
    
    existing_info["id"]=patient_id  #isme id ka column nahi the jo ki Parient model me required tha 
    pat_pyd_obj=Patient(**existing_info)    #converted now pat-pyd_obj have all key and values
    existing_info=pat_pyd_obj.model_dump(exclude='id') #json file me id key value pair ka part nahi h , key value pair id ke items h
    
    
    data[patient_id]=existing_info
    
    
    save_data(data)
    return JSONResponse(status_code=200, content={'message':'patient updated'})



#to delete the data
@app.delete("/delete/{patient_id}")
def delete(patient_id:str):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail="Patient not found")
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200,content={'message':'patient deleted'})