from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator
from typing import List, Dict
from fastapi.middleware.cors import CORSMiddleware
from utils import parse_time, format_time, merge_intervals, find_free_slots, WORK_START, WORK_END

# Below are required for frontend integration 
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request



# Creating app server using FastAPI
app = FastAPI(
    title="Smart Meeting Planner",
    description="A FastAPI service to suggest meeting time slots based on users' busy schedules",
    version="1.0.0"
)

# Allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- In-memory storage ---
users_busy: Dict[int, List[List[str]]] = {
    1: [["09:00", "10:30"], ["13:00", "14:00"]],
    2: [["11:00", "12:00"], ["15:00", "16:00"]]
}
booked_slots: List[List[str]] = []  # shared booked meetings

# Mount template and static
app.mount('/static', StaticFiles(directory='static'), name='static')
templates = Jinja2Templates(directory='templates')


def validate_time_slot(value: List[str]):
    if len(value) != 2:
        raise ValueError("Slot must have exactly 2 time strings")
    try:
        start = parse_time(value[0])
        end = parse_time(value[1])
        if start >= end:
            raise ValueError(f"Start time {value[0]} must be before end time {value[1]}")
    except ValueError as e:
        raise ValueError(str(e))
    return value

# --- Pydantic Models ---
class UserBusySlots(BaseModel):
    id: int
    busy: List[List[str]]  # e.g., [["09:00", "10:30"], ["13:00", "14:00"]]

    @field_validator("busy")
    @classmethod
    def validate_busy_slots(cls, v):
        for slot in v:
            validate_time_slot(slot)
        return v

class UsersSlotsPayload(BaseModel):
    users: List[UserBusySlots]

class BookSlotRequest(BaseModel):
    slot: List[str]  # ["14:00", "15:00"]

    @field_validator("slot")
    @classmethod
    def validate_slot(cls, v):
        return validate_time_slot(v)


# --- Routes ---
@app.get("/")
def root():
    return {"message": "Smart Meeting Planner API is running!"}

@app.post("/slots")
def store_user_slots(payload: UsersSlotsPayload):
    """ Stores busy time slots for each user (in memory). """
    for user in payload.users:
        if not user.busy:
            raise HTTPException(status_code=400, detail=f"User {user.id} has no busy slots.")
        users_busy[user.id] = user.busy
    return {"message": "Busy slots stored successfully", "user_count": len(users_busy)}


@app.get("/suggest")
def suggest_slots(duration: int = 30):
    if not users_busy:
        raise HTTPException(status_code=400, detail="No user slots available. Submit to /slots first.")
    
    # Combine all busy intervals
    all_busy = []
    for slots in users_busy.values():
        all_busy.extend(slots)

    # Merge overlapping
    merged_busy = merge_intervals(all_busy)

    # Find free slots
    free_slots = find_free_slots(merged_busy, duration)

    return {"free_slots": free_slots}


from fastapi import Path

@app.get("/calendar/{user_id}")
def get_user_calendar(user_id: int = Path(..., description="User ID")):
    if user_id not in users_busy:
        raise HTTPException(status_code=404, detail="User not found.")

    # Combine busy + booked, avoiding duplicates
    busy_set = set(tuple(slot) for slot in users_busy[user_id])
    combined = busy_set.union(set(tuple(slot) for slot in booked_slots))

    calendar = sorted([list(slot) for slot in combined], key=lambda s: s[0])

    return {
        "user_id": user_id,
        "calendar": calendar
    }


@app.post("/book")
def book_slot(request: BookSlotRequest):
    new_start, new_end = request.slot
    new_start_dt = parse_time(new_start)
    new_end_dt = parse_time(new_end)

    # Check if within work hours
    work_start_dt = parse_time(WORK_START)
    work_end_dt = parse_time(WORK_END)
    if new_start_dt < work_start_dt or new_end_dt > work_end_dt:
        raise HTTPException(status_code=400, detail=f"Slot {request.slot} is outside work hours ({WORK_START}-{WORK_END}).")

    # Gather all blocked slots (busy + booked)
    all_blocked = []
    for slots in users_busy.values():
        all_blocked.extend(slots)
    all_blocked.extend(booked_slots)

    # Check overlap
    for start, end in all_blocked:
        start_dt = parse_time(start)
        end_dt = parse_time(end)
        if not (new_end_dt <= start_dt or new_start_dt >= end_dt):
            raise HTTPException(status_code=409, detail=f"Slot {request.slot} overlaps with existing booking or busy time.")

    # ✅ Normalize slot as tuple for reliable comparison
    slot_tuple = tuple(request.slot)

    # ✅ Add to booked_slots only if not already present
    if slot_tuple not in map(tuple, booked_slots):
        booked_slots.append(request.slot)

    # ✅ Add slot to each user's busy list with deduplication
    for user_id in users_busy:
        busy_set = set(tuple(slot) for slot in users_busy[user_id])
        busy_set.add(slot_tuple)
        users_busy[user_id] = list(map(list, sorted(busy_set, key=lambda s: s[0])))

    return {"message": "Slot booked successfully", "slot": request.slot}


# Route to serve the HTML page
@app.get('/ui', response_class=HTMLResponse)
def serve_ui(request: Request):
    return templates.TemplateResponse('index.html', {'request': request})