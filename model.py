import pandas as pd
from sklearn.tree import DecisionTreeClassifier

def train_model():
    data = pd.read_csv("data.csv")

    X = data[['study_hours', 'marks']]
    y = data['difficulty']

    model = DecisionTreeClassifier()
    model.fit(X, y)

    return model