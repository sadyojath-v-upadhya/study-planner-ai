from datetime import datetime, timedelta

# Fixed meal timings
MEALS = [
    {"name": "🍳 Breakfast", "start": "08:00", "end": "08:30"},
    {"name": "🍛 Lunch", "start": "13:00", "end": "14:00"},
    {"name": "🍽 Dinner", "start": "20:00", "end": "20:30"},
]


# Convert minutes → readable format
def format_time_from_minutes(total_minutes):
    total_minutes = round(total_minutes / 15) * 15

    h = total_minutes // 60
    m = total_minutes % 60

    parts = []
    if h > 0:
        parts.append(f"{h} hour" if h == 1 else f"{h} hours")
    if m > 0:
        parts.append(f"{m} minutes")

    return " ".join(parts)


# Normalize ML predicted minutes to fit available time
def normalize_time(subjects, total_available_minutes):
    total_predicted = sum(s.get('predicted_minutes', 0) for s in subjects)

    # Prevent division by zero
    if total_predicted == 0:
        equal_time = total_available_minutes // len(subjects)

        for sub in subjects:
            sub['allocated_minutes'] = equal_time
            sub['allocated_time'] = format_time_from_minutes(equal_time)

        return subjects

    for sub in subjects:
        ratio = sub['predicted_minutes'] / total_predicted
        minutes = int(ratio * total_available_minutes)

        # Ensure minimum time
        if minutes < 30:
            minutes = 30

        sub['allocated_minutes'] = minutes
        sub['allocated_time'] = format_time_from_minutes(minutes)

    return subjects


# Main scheduler
def generate_schedule(subjects, start_time, end_time, break_time=10):
    schedule = []

    current_time = datetime.strptime(start_time, "%H:%M")
    end_limit = datetime.strptime(end_time, "%H:%M")

    # Convert meals
    meal_times = []
    for meal in MEALS:
        meal_times.append({
            "name": meal["name"],
            "start": datetime.strptime(meal["start"], "%H:%M"),
            "end": datetime.strptime(meal["end"], "%H:%M")
        })

    for i, sub in enumerate(subjects):

        minutes = sub['allocated_minutes']

        while minutes > 0:

            if current_time >= end_limit:
                return schedule

            next_block = current_time + timedelta(minutes=minutes)

            if next_block > end_limit:
                next_block = end_limit

            # Check meal conflict
            conflict_meal = None
            for meal in meal_times:
                if current_time < meal["start"] < next_block:
                    conflict_meal = meal
                    break

            if conflict_meal:
                # Study before meal
                schedule.append({
                    "name": sub['name'],
                    "start": current_time.strftime("%H:%M"),
                    "end": conflict_meal["start"].strftime("%H:%M"),
                    "type": "study"
                })

                # Meal
                schedule.append({
                    "name": conflict_meal["name"],
                    "start": conflict_meal["start"].strftime("%H:%M"),
                    "end": conflict_meal["end"].strftime("%H:%M"),
                    "type": "meal"
                })

                used = int((conflict_meal["start"] - current_time).total_seconds() / 60)
                minutes -= used
                current_time = conflict_meal["end"]

            else:
                used = int((next_block - current_time).total_seconds() / 60)

                schedule.append({
                    "name": sub['name'],
                    "start": current_time.strftime("%H:%M"),
                    "end": next_block.strftime("%H:%M"),
                    "type": "study"
                })

                current_time = next_block
                minutes -= used

        # Break (if not last)
        if i < len(subjects) - 1 and current_time < end_limit:
            break_end = current_time + timedelta(minutes=break_time)

            if break_end > end_limit:
                break

            schedule.append({
                "name": "🟢 Break",
                "start": current_time.strftime("%H:%M"),
                "end": break_end.strftime("%H:%M"),
                "type": "break"
            })

            current_time = break_end

    return schedule