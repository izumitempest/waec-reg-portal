import json
import os
import csv
from dataclasses import dataclass, asdict
from typing import List, Optional
from datetime import datetime

DB_FILE = "candidates.json"

@dataclass
class Candidate:
    registration_id: str
    full_name: str
    dob: str
    gender: str
    school: str
    subjects: List[str]
    status: str = "Registered"

    def to_dict(self):
        return asdict(self)

    @property
    def age(self) -> int:
        try:
            today = datetime.today()
            dob_dt = datetime.strptime(self.dob, "%d/%m/%Y")
            return today.year - dob_dt.year - ((today.month, today.day) < (dob_dt.month, dob_dt.day))
        except ValueError:
            return 0

def load_candidates() -> List[Candidate]:
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, "r") as f:
        try:
            data = json.load(f)
            return [Candidate(**item) for item in data]
        except json.JSONDecodeError:
            return []

def save_candidates(candidates: List[Candidate]):
    with open(DB_FILE, "w") as f:
        json.dump([c.to_dict() for c in candidates], f, indent=4)

def add_candidate(candidate: Candidate):
    candidates = load_candidates()
    candidates.append(candidate)
    save_candidates(candidates)

def export_to_csv(filename: str = "candidates_export.csv"):
    candidates = load_candidates()
    if not candidates:
        return False
    
    keys = ["registration_id", "full_name", "dob", "gender", "school", "status", "subjects"]
    with open(filename, "w", newline="") as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        for c in candidates:
            d = c.to_dict()
            d["subjects"] = ", ".join(d["subjects"])
            dict_writer.writerow(d)
    return True

SUBJECTS = [
    "Mathematics", "English Language", "Civic Education", "Biology", 
    "Physics", "Chemistry", "Further Mathematics", "Economics", 
    "Geography", "Agricultural Science", "Government", "Literature-in-English",
    "Christian Religious Studies", "Islamic Studies", "Financial Accounting"
]
