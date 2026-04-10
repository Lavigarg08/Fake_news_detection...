# train.py
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from model_store import save_model

# Expect data/news.csv with columns: text,label (0=fake,1=real)
data = pd.read_csv("data/news.csv")
X_train, X_test, y_train, y_test = train_test_split(
    data["text"], data["label"], test_size=0.2, random_state=42
)

vec = TfidfVectorizer(stop_words="english", max_features=5000)
Xtr = vec.fit_transform(X_train)
Xte = vec.transform(X_test)

clf = LogisticRegression(max_iter=1000)
cal = CalibratedClassifierCV(clf, cv=3)
cal.fit(Xtr, y_train)

pred = cal.predict(Xte)
print("Accuracy:", accuracy_score(y_test, pred))

# Save vectorizer + calibrated model
save_model("vectorizer", vec)
save_model("text_calibrated", cal)