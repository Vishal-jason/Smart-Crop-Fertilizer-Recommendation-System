import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

# 📥 Load dataset
df = pd.read_csv("fertilizer.csv")

# 🔍 Fix column names (important safety step)
df.columns = df.columns.str.strip()

# 🧠 Convert categorical columns to numbers
df['Soil Type'] = df['Soil Type'].astype('category').cat.codes
df['Crop Type'] = df['Crop Type'].astype('category').cat.codes
df['Fertilizer Name'] = df['Fertilizer Name'].astype('category')

# 🎯 Features (INPUT)
X = df[['Temparature', 'Humidity', 'Moisture', 'Soil Type', 'Crop Type']]

# 🎯 Target (OUTPUT)
y = df['Fertilizer Name']

# 🤖 Train model
model = RandomForestClassifier()
model.fit(X, y)

# 💾 Save model
joblib.dump(model, "fertilizer_model.pkl")

print("✔ Fertilizer model trained successfully!")