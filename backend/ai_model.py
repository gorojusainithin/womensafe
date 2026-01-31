import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib


# Training Data (Demo)
data = {
"light": [1,0,1,0,1,0],
"crowd": [5,1,4,0,3,1],
"crime": [0,1,0,1,0,1],
"risk": [0,1,0,1,0,1]
}


df = pd.DataFrame(data)


X = df[["light","crowd","crime"]]
y = df["risk"]


model = RandomForestClassifier()
model.fit(X,y)


joblib.dump(model,"risk_model.pkl")
print("Model Trained")