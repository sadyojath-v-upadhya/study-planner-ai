import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

def train_time_model():
    data = pd.read_csv("time_data.csv")

    # Convert difficulty → number
    le = LabelEncoder()
    data['difficulty'] = le.fit_transform(data['difficulty'])

    X = data[['study_hours', 'marks', 'difficulty']]
    y = data['time_needed']

    model = RandomForestRegressor()
    model.fit(X, y)

    return model, le