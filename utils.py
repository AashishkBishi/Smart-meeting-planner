# (helper functions like slot calculation)

from typing import List, Tuple
from datetime import datetime, timedelta

# Time format: "HH:MM"
TIME_FORMAT = "%H:%M"
WORK_START = "09:00"
WORK_END = "18:00"

def parse_time(time_str: str) -> datetime:
    return datetime.strptime(time_str, TIME_FORMAT)

def format_time(time_obj: datetime) -> str:
    return time_obj.strftime(TIME_FORMAT)

def merge_intervals(intervals: List[Tuple[str, str]]) -> List[Tuple[str, str]]:
    # Convert to datetime
    intervals = sorted([(parse_time(start), parse_time(end)) for start, end in intervals])
    merged = []
    for current in intervals:
        if not merged or merged[-1][1] < current[0]:
            merged.append(current)
        else:
            merged[-1] = (merged[-1][0], max(merged[-1][1], current[1]))
    return [(format_time(s), format_time(e)) for s, e in merged]

def find_free_slots(merged_busy: List[Tuple[str, str]], duration: int) -> List[Tuple[str, str]]:
    if duration <= 0:
        return []

    free_slots = []
    work_start_dt = parse_time(WORK_START)
    work_end_dt = parse_time(WORK_END)
    duration_td = timedelta(minutes=duration)

    # We want to find gaps between WORK_START and WORK_END
    # A simple way: add "virtual" busy slots before and after work hours
    # This makes the "between busy intervals" logic cover everything.
    
    # Sort and filter merged_busy just in case, and convert to datetime objects
    busy_dts = []
    for s, e in merged_busy:
        try:
            sd, ed = parse_time(s), parse_time(e)
            if sd < ed: # Only consider valid intervals
                busy_dts.append((sd, ed))
        except ValueError:
            continue
    
    busy_dts.sort()

    # Add virtual busy slots to bound the search
    # (min_time, WORK_START) and (WORK_END, max_time)
    # Using a very early and very late time
    extended_busy = [(datetime.min, work_start_dt)] + busy_dts + [(work_end_dt, datetime.max)]
    
    # Re-merge to handle overlaps with work boundaries
    merged_extended = []
    for current in extended_busy:
        if not merged_extended or merged_extended[-1][1] < current[0]:
            merged_extended.append(current)
        else:
            merged_extended[-1] = (merged_extended[-1][0], max(merged_extended[-1][1], current[1]))

    # Now find gaps in merged_extended
    for i in range(len(merged_extended) - 1):
        gap_start = merged_extended[i][1]
        gap_end = merged_extended[i + 1][0]
        
        # Split gap into slots of 'duration'
        current_slot_start = gap_start
        while current_slot_start + duration_td <= gap_end:
            slot_end = current_slot_start + duration_td
            free_slots.append((format_time(current_slot_start), format_time(slot_end)))
            current_slot_start = slot_end
            if len(free_slots) >= 3:
                return free_slots

    return free_slots
