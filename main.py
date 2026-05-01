from model import train_model
from planner import allocate_time

# Step 1: Train model
model = train_model()

# Step 2: User input (you can change values)
subjects = [
    {"name": "Math", "study_hours": 2, "marks": 50},
    {"name": "English", "study_hours": 4, "marks": 80},
    {"name": "Science", "study_hours": 3, "marks": 65}
]

# Step 3: Predict difficulty
for sub in subjects:
    prediction = model.predict([[sub['study_hours'], sub['marks']]])
    sub['difficulty'] = prediction[0]

# Step 4: Allocate time
result = allocate_time(subjects, total_hours=5)

# Step 5: Print timetable
print("\n📚 Study Plan:\n")
for r in result:
    print(f"{r['name']} → {r['allocated_time']} hrs ({r['difficulty']})")