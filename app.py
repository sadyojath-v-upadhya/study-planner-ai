from flask import Flask, render_template, request
from model import train_model
from planner import normalize_time, generate_schedule
from time_model import train_time_model
from datetime import datetime

app = Flask(__name__)

# ML models
difficulty_model = train_model()
time_model, encoder = train_time_model()


@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    schedule = None

    if request.method == 'POST':
        subjects = []

        names = request.form.getlist('name')
        hours = request.form.getlist('hours')
        marks = request.form.getlist('marks')

        start_time = request.form.get('start_time')
        end_time = request.form.get('end_time')

        if not start_time or not end_time:
            return render_template('index.html', result=None, schedule=None)

        start = datetime.strptime(start_time, "%H:%M")
        end = datetime.strptime(end_time, "%H:%M")

        total_minutes = int((end - start).total_seconds() / 60)

        break_time = request.form.get('break_time')
        break_time = int(break_time) if break_time else 10

        for i in range(len(names)):
            if not names[i] or not hours[i] or not marks[i]:
                continue

            sub = {
                "name": names[i],
                "study_hours": float(hours[i]),
                "marks": float(marks[i])
            }

            # ML 1 → difficulty
            difficulty = difficulty_model.predict([[sub['study_hours'], sub['marks']]])[0]
            sub['difficulty'] = difficulty

            # Encode difficulty
            encoded_diff = encoder.transform([difficulty])[0]

            # ML 2 → predict minutes
            predicted_minutes = time_model.predict([[
                sub['study_hours'],
                sub['marks'],
                encoded_diff
            ]])[0]

            predicted_minutes = predicted_minutes if predicted_minutes > 0 else 60
            sub['predicted_minutes'] = int(predicted_minutes)

            subjects.append(sub)

        # Normalize to fit available time
        result = normalize_time(subjects, total_minutes)

        # Generate schedule
        schedule = generate_schedule(result, start_time, end_time, break_time)

    return render_template('index.html', result=result, schedule=schedule)


if __name__ == '__main__':
    app.run(debug=True)