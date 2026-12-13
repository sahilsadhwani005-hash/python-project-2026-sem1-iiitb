from fastapi import FastAPI,HTTPException
import json
from pydantic import BaseModel,Field
from datetime import datetime
import os
from typing import Annotated
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="EMS Server" , description="This is the server page of the IIITB EMS Server made by Team TBD")

# Resolving CORS Permission to backend (Just assume permission to establish connection between frontend and backend) 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(CURRENT_DIR, "data.json")
PASS_DIR = os.path.join(CURRENT_DIR, "pass.json")

class Event(BaseModel):
    title: str | None = None
    password: str | None = None
    description: str | None = None
    venue: str | None = None
    date: str | None = None
    club: str | None = None
    members: list[str] | None = None
    guests: list[str] | None = None
    participants: list[str] | None = None
    volunteers: list[str] | None = None
    need_volunteers: bool | None = None

class Club(BaseModel):
    members: list[str] | None = None
    events: list[Event] | None = None

class Member(BaseModel):
    name: str | None = None
    isCore: bool | None = None

#HELPER FUNCTIONS
#--------------------------------------------------------------------------------------------------------------------------------------------------
 #date1 = date1STRING.split("-") -> Strings
def comes_after(date1 : str , date2 : str):
    if date_valid(date1) and date_valid(date2):
        d1 = list(map(int, date1.split("-")))
        d2 = list(map(int, date2.split("-")))
        if(d1[2] > d2[2]):
            return True
        elif(d1[2] < d2[2]):
            return False
        if(d1[1] > d2[1]):
            return True
        elif(d1[1] < d2[1]):
            return False
        if(d1[0] > d2[0]):
            return True
        elif(d1[0] < d2[0]):
            return False
        else:
            return True

def date_valid(date: str):

#1/1/1 -> 

    #isinstance is a built in function that in this case just checks if our variable date is a string or not (if not, it returns false)
    if not isinstance(date, str): #Must be a string
        return False

    parts = date.strip().split("-") #Must be ..-..-.., cannot be ..-.. or ..- or anything like that
    if len(parts) != 3:
        return False

    day_s, month_s, year_s = parts
    if not (len(day_s) == 2 and len(month_s) == 2 and len(year_s) == 4): #Has to be correctly formatted in the form DD/MM/YYYY, it cannot be D/M/YY or anything similar like 1/1/26 or 12/1/26, it HAS to be 12/01/2026
        return False
    if not (day_s.isdigit() and month_s.isdigit() and year_s.isdigit()):
        return False

    day, month, year = int(day_s), int(month_s), int(year_s)
    if not (1 <= month <= 12 and year >= 1):
        return False

    is_leap = (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)
    days_in_month = [31, 29 if is_leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

    return 1 <= day <= days_in_month[month - 1]

#HELPER FUNCTIONS PART 2
#------------------------------------------------------------------------------------------------------------------------------------------------------------------
def load_data():
    with open(DATA_DIR, "r", encoding="utf-8") as file:
        return json.load(file)

def save_data(data):
    with open(DATA_DIR, "w" , encoding = "utf-8") as file:                     # This is the code for saving the data in file DATA_DIR .
        json.dump(data, file, indent = 8)

def load_pass():
    with open(PASS_DIR , "r" , encoding = "utf-8") as file:
        return json.load(file)

def save_pass(data):
    with open(PASS_DIR , "w" , encoding = "utf-8") as file:
        return json.dump(data , file , indent = 8)

def find_position(club : str):
    data = load_data()
    for i in range(len(data)):
        if club.strip().lower() == data[i]["club"].strip().lower():
            return i
    return -1

def check_password(club , password):
    with open(PASS_DIR, "r", encoding="utf-8") as file:
                data=  json.load(file)
                for c in data:
                    if c['club'] == club.lower().strip() and c['pass'] == password: return True
                return False

def find_position_of_event(event: str, club: str):
    data = load_data()
    if (find_position(club) != -1):
        for i in range(len(data[find_position(club)]["events"])):
            #data([find_position(club)]["events"] is a list, then in that list are dictionaries
            if event != None:
                if event.strip().lower() == data[find_position(club)]["events"][i]["title"].strip().lower():
                    return i
    return -1

#Old Function    
#def sortByDate(lst):
 #   return sorted(lst, key=lambda x: datetime.strptime(x['date'], '%d-%m-%Y'), reverse=False)

#New Function
def get_date_key(event):
    date_str = event.get("date", "")
    if not date_valid(date_str):
        return (9999, 12, 31)
    day, month, year = map(int, date_str.strip().split("-"))
    return (year, month, day)

def sortByDate(lst):
    return sorted(lst, key=get_date_key, reverse=False)

def searchInList(key , lst , target):
    for i in lst:
        if (isinstance(i.get(key), str) and isinstance(target,str)):
            if i.get(key).strip().lower() == target.strip().lower():
                return True
        else: 
            if i.get(key) == target:
                return True
    return False

def find_member_position(club : str , member : str):
    data = load_data()
    if (find_position(club) != -1):
        for i in range(len(data[find_position(club)]["members"])):
            if (data[find_position(club)]["members"][i]["name"].lower().strip() == member.lower().strip()):
                 return i

        return -1
    else:
        raise HTTPException(status_code = 404 , detail = "Club not found.")         # Use in @app.patch doubtfull to me .        


def find_pass_position(club_name : str):
    data = load_pass()

    for clubs in range(len(data)):
        if data[clubs]["club"] == club_name.lower().strip():
            return clubs

    return -1

def password_strength(password : str):                       
    iscount = False
    isDigit = False
    isUpper = False
    isLower = False
    isSpecial = False

    if (len(password) >= 8) : iscount = True
    for i in password:
        if (i.isupper()):
            isUpper = True
        elif (i.islower()): 
            isLower = True
        if (i.isdigit()): 
            isDigit = True
        if (not i.isalnum()): 
            isSpecial = True

    if iscount and isDigit and isSpecial and isUpper and isLower:
        return True
    else:
        return False

#---------------------------------------------------------------------------------------------------------------------------------------------------

@app.get("/")
def home_page():
    return {"Welcome to the EMS" : "Made by Team TBD", "Manual: " : "/docs"}

@app.get("/health")
def health():
    return {"status" : "ONLINE!"}

#GET EVENT 
@app.get("/events", summary="Get All Events", response_model=list[Event] , status_code= 200)
def get_event(club_name: str | None = None , event_name: str| None=None, date_after: str = "01-01-0001"):
    if (date_valid(date_after)):
        events = []
        event_search = load_data()
        for event in event_search:
            if club_name is not None and club_name.lower() not in event["club"].lower() :
                continue       

            for j in range(len(event["events"])):
                ev = event["events"][j] 

                if date_after is not None and not comes_after(ev.get("date", ""), date_after):
                    continue

                if event_name is not None:
                    if event_name.lower() not in ev["title"].strip().lower():
                        continue

                copy = ev.copy()
                copy["club"] = event["club"]
                events.append(copy)
        events = sortByDate(events)
        return events
    else:
        raise HTTPException(status_code = 400, detail = "Invalid Date (must be of the format 'DD-MM-YYYY')")

#POST EVENT
@app.post("/events" , status_code = 201)
#TODO Remove the default case of str role = club core
def add_events(role : str, club: str, body: Event,password : str | None = None):
    #print(password)
    if check_password(club.lower().strip(), password):
        if role.strip().lower() == "club core":
            #Loading data from JSON
            data = load_data()
            position = find_position(club)

            if(position == -1):
                raise HTTPException(status_code=404, detail="Club not found")

            #Appending to events        
            event_details = body.model_dump(exclude_none = True)
            event_details.pop("password", None)

            #NOTE -> HERE, EMPTY TITLES ARE VALID!

            if event_details.get("title") != None and date_valid(event_details.get("date")):
                if searchInList("title", data[position]["events"] , event_details["title"] ): 
                    raise HTTPException(status_code=409 , detail="Event already exist")
                else:
                    data[position]["events"].append(event_details)
                    #Saving the event details to the json
                    with open(DATA_DIR, "w", encoding="utf-8") as file:
                        json.dump(data, file, indent=8)
            else: 
                raise HTTPException(status_code = 404, detail = "No event title provided, or date is invalid")

        else:
            raise HTTPException(status_code=403, detail="Access Denied.")
    else:raise HTTPException(status_code=403, detail="Access Denied.")

#DELETE EVENTS
@app.delete("/events" , status_code = 204)
def delete_events(club : str ,role : str,title : str | None = None, password : str | None = None):
    if check_password(club.lower().strip(),password):
        if role.strip().lower() == "club core":
            #Loading data from JSON
            data = load_data()
            positionOfClub = find_position(club)
            positionOfEvent = find_position_of_event(title, club)

            if (positionOfClub != -1 and positionOfEvent != -1):

                data[positionOfClub]["events"].pop(positionOfEvent)

                with open (DATA_DIR, "w" , encoding="utf-8") as file:
                    json.dump(data, file, indent = 8)
            else:
                raise HTTPException(status_code=404 , detail="Club or Event not found.")
        else:
            raise HTTPException(status_code=403 , detail="Access Denied.")
    else: raise HTTPException(status_code=403 , detail="Access Denied.")

#PATCH EVENT
@app.patch("/events", status_code = 200)
def patch_events(body: Event, event: str , club:str, role: str , password:str|None = None):
    if check_password(club.lower().strip(),password):
        if role.strip().lower() == "club core" or role.strip().lower() == "club member":
            data = load_data()
            positionOfClub = find_position(club)
            positionOfEvent = find_position_of_event(event, club)
            changes = body.model_dump(exclude_none=True)
            if ("date" not in changes or date_valid(changes.get("date" , ""))):
                if (positionOfClub != -1 and positionOfEvent != -1 ):
                    for key,value in changes.items():
                        data[positionOfClub]["events"][positionOfEvent][key] = value

                    with open (DATA_DIR, "w" , encoding="utf-8") as file:
                        json.dump(data, file, indent = 8)
                else:
                    raise HTTPException(status_code=404 , detail="Club or Event not found.")
            else:
                raise HTTPException(status_code = 400, detail = "Invalid date")
        else:
            raise HTTPException(status_code=403, detail = "Access Denied.")
    else: raise HTTPException(status_code=403, detail = "Access Denied.")

# ANALYTICS : Core member , Club Member And Participant
@app.get("/analytics/core", status_code=200)
def number_of_events_for_each_club_core(club_name: str | None = None , core_name: str | None = None):
    core_members_of_this_club = {}
    events = load_data()
    for event in events:
        if club_name is not None and club_name.lower().strip() not in event["club"].lower():
            continue

        club_members_list = event.get("members", []) or []
        core_names_set = set()

        for j in club_members_list:
            if j.get("isCore") is True:
                core_names_set.add(j.get("name").strip().lower())

        events_of_this_club = event["events"]

        for ev in events_of_this_club:
            members_of_this_event = ev.get("members",[]) or []

            for member_name in members_of_this_event:

                if member_name.strip().lower() not in core_names_set:
                    continue

                if core_name is not None and core_name.lower().strip() != member_name.lower().strip():
                    continue

                core_members_of_this_club[member_name] = core_members_of_this_club.get(member_name,0) + 1

    return core_members_of_this_club

@app.get("/analytics/member", status_code=200)
def number_of_events_for_each_club_member(club_name: str | None = None , member : str | None = None):
    events_participation_of_non_core_members = {}
    data = load_data()
    for club in data:
        if club_name is not None and club_name.strip().lower() not in club["club"].strip().lower():
            continue

        club_members_list = club.get("members", []) or []
        member_set = set()

        for j in club_members_list:
            if j.get("isCore") is False:
                member_set.add(j.get("name").strip().lower())

        events_of_this_club = club["events"]

        for ev in events_of_this_club:
            volunteers_of_this_event = ev.get("volunteers",[]) or []

            for member_name in volunteers_of_this_event:

                if member_name.strip().lower() not in member_set:
                    continue

                if member is not None and member.strip().lower() not in member_name.strip().lower():
                    continue

                events_participation_of_non_core_members[member_name] = events_participation_of_non_core_members.get(member_name,0) + 1

    return events_participation_of_non_core_members

@app.get("/analytics/students", status_code=200)
def number_of_events_students_participated(club_name : str | None = None , student : str | None = None):
    students_participation = {}
    data = load_data()
    for club in data:
        if club_name is not None and club_name.strip().lower() not in club["club"].strip().lower():
            continue

        for event in club["events"]:
            participants_of_this_event = (event.get("participants" , []))
            participants_of_this_event_set = set(event.get("participants" , []))

            for student_name in participants_of_this_event:

                if student_name not in participants_of_this_event_set:
                    continue

                if student is not None and student.strip().lower() not in student_name.strip().lower():
                    continue

                students_participation[student_name] = students_participation.get(student_name,0) + 1

    return students_participation

@app.get("/club", status_code=200)
def get_clubs(club_name:str | None = None , event_name:str|None = None,member_name:str|None = None):
    data = load_data()
    results = []
    for club in data:
        if(event_name is not None and not searchInList("title" , club.get("events", "") , event_name)): 
            continue
        if(member_name is not None and not searchInList("name" , club.get("members", "") , member_name)):
            continue
        if(club_name is not None and not club_name.strip().lower() in club["club"].strip().lower()):
            continue
        results.append(club)
    if results == []:
        raise HTTPException(status_code = 404, detail = "Club/Event/Member not found")
    else:
        return results

@app.post("/club", status_code = 201)
def add_club(club_name : str , password : str):
    data1 = load_data()
    data2 = load_pass()
    if (find_position(club_name) == -1):
        if (password_strength(password)):
            data1.append({"club" : club_name.strip().lower() , "members" : [] , "events" : []})
            data2.append({"club" : club_name.strip().lower() , "pass" : password})

            save_data(data1)
            save_pass(data2)
        else: raise HTTPException(status_code = 400, detail = "Password is not strong enough." )
    else:
        raise HTTPException(status_code = 409 , detail = "Club already exists")          # Here I have doubt on status code .
    
@app.delete("/club", status_code=204)
def delete_club(club_name : str , password : str):
    if check_password(club_name, password):
        if (find_position(club_name) != -1):
            if (find_pass_position(club_name) != -1): 
                data1 = load_data()
                data1.pop(find_position(club_name))
                save_data(data1)
                data2 = load_pass()
                data2.pop(find_pass_position(club_name))
                save_pass(data2)
            else: raise HTTPException(status_code = 403 , detail = "Access Denied" )                 
        else: raise HTTPException(status_code = 404 , detail = "Club not found")       
    else: raise HTTPException (status_code = 403, detail = "Access Denied.")  

@app.patch("/club", status_code=200)
def update_club_name(initial_club_name : str , new_club_name : str , new_password : str , initial_password : str):
    if (find_position(initial_club_name) != -1):
        if (find_pass_position(initial_club_name) != -1) and (check_password(initial_club_name , initial_password)):
            if (password_strength(new_password)): 
                data1 = load_data()
                data2 = load_pass()

                data1[find_position(initial_club_name)]["club"] = new_club_name.strip().lower()
                data2[find_pass_position(initial_club_name)]["pass"] = new_password
                data2[find_pass_position(initial_club_name)]["club"] = new_club_name.strip().lower()    

                save_data(data1)
                save_pass(data2)
            else: raise HTTPException(status_code = 400, detail = "Password is not strong enough." )
        else: raise HTTPException(status_code = 403 , detail = "Access Denied")                          
    else: raise HTTPException(status_code = 404 , detail = "club not found! ")  

@app.post("/{club_name}/{event_name}/volunteer", status_code=201)                                       
def add_volunteer(club_name : str , volunteer : str , event : str, password : str):
    data = load_data()
    if (volunteer.strip().lower() not in data[find_position(club_name)]["events"][find_position_of_event(event, club_name)].get("volunteers")): #This line just checks if the given person ('s name) is already a volunteer (volunteer list has already the same name)
        #NOTE -> Realistically, this step to check for volunteers should be done after the password check, but here it does not matter here, so why fix something that ain't broke?
        if (find_position(club_name) != -1):
            if ((find_position_of_event(event , club_name) != -1)):
                if check_password(club_name, password):
                    data[find_position(club_name)]["events"][find_position_of_event(event , club_name)].setdefault("volunteers", []).append(volunteer)
                    #saving via functions.
                    save_data(data)
                else:
                    raise HTTPException(status_code = 403, detail = "Access Denied.")
            else:
                raise HTTPException(status_code=404, detail="Event not found")
        else:
            raise HTTPException(status_code=404, detail="Club not found")
    else:
        raise HTTPException(status_code=409, detail="Volunteer already exists.")

@app.get("/{club_name}/{event_name}/volunteers", status_code=200)
def get_volunteer_name_for_event(event_name : str , club_name : str):
    data = load_data()
    if (find_position(club_name) != -1):
        if (find_position_of_event(event_name , club_name) != -1):
            return data[find_position(club_name)]["events"][find_position_of_event(event_name, club_name)].get("volunteers", [])
        else:
            raise HTTPException(status_code = 404 , detail = "Event not found.")
    else:
        raise HTTPException(status_code = 404 , detail = "Volunteers not found.")

@app.post("/{club_name}/club_member", status_code=201)
def add_club_member(club_name : str , mem_body : Member , password : str):
    data1 = load_data()
    if(find_position(club_name) != -1):
        if (check_password(club_name , password)):
            d = mem_body.model_dump(exclude_none = True)
            if (d["name"] not in data1[find_position(club_name)]["members"]):
                data1[find_position(club_name)].setdefault("members", []).append(d)      
                save_data(data1)
            else : raise HTTPException(status_code = 409, detail = "Member already exists.")
        else: raise HTTPException(status_code = 403 , detail = "Password is incorrect")            
    else: raise HTTPException(status_code = 404 , detail = "Club not found")               

@app.patch("/{club_name}/club_member", status_code=200)

def update_club_member(club_name : str , body : list[Member] , password : str):
    data = load_data()
    if (check_password(club_name , password)):
        for member in body:
            d = member.model_dump(exclude_none = True)
            if (find_member_position(club_name, d["name"]) != -1):
                data[find_position(club_name)]["members"][find_member_position(club_name , d["name"])].update(d)
                save_data(data)
            else : raise HTTPException(status_code = 404 , detail = "Club Member not found")    
    else: raise HTTPException(status_code = 403 , detail = "Access Denied")                

@app.delete("/{club_name}/club_member",  status_code=204)
def del_club_member(club_name : str , club_member : str , password : str):
    data = load_data()
    if (find_member_position(club_name , club_member) != -1):
        if (check_password(club_name , password)):
            data[find_position(club_name)]["members"].pop(find_member_position(club_name , club_member))
            save_data(data)

        else: raise HTTPException(status_code = 403 , detail = "Access Denied")              
    else: raise HTTPException(status_code = 404 , detail = "Club member not found")          
