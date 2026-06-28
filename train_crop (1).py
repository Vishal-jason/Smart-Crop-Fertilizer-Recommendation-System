import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

df = pd.read_csv("crop.csv")

X = df[['N','P','K','temperature','humidity','ph','rainfall']]
y = df['Crop']

model = RandomForestClassifier()
model.fit(X, y)

joblib.dump(model, "crop_model.pkl")
print("Crop model trained")