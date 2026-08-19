import pandas as pd
import numpy as np
import pickle
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

nltk.download('stopwords')
nltk.download('punkt')

# ---- Sample training data (replace with your Kaggle dataset) ----
# Your CSV must have columns: 'message' and 'label' (0 = normal, 1 = suspicious)
# Example Kaggle dataset: "Drug-Related Social Media Posts Dataset"

training_data = [

    # 🔴 Suspicious (drug-related)
    ("selling weed cheap dm me", 1),
    ("got cocaine available hit me up", 1),
    ("best quality meth in town", 1),
    ("heroin for sale anonymous delivery", 1),
    ("buy xanax without prescription", 1),
    ("mdma pills available tonight", 1),
    ("coke delivery fast and discreet", 1),
    ("drop location for the stuff", 1),
    ("got the pack ready cash only", 1),
    ("need a plug for drugs urgently", 1),
    ("420 friendly smoke session tonight", 1),
    ("bulk supply available contact fast", 1),
    ("selling drugs in bulk cheap rate", 1),
    ("high quality stuff available now", 1),
    ("message me for illegal items", 1),
    ("secret delivery available dm fast", 1),
    ("looking for buyers for product", 1),
    ("no prescription pills available", 1),
    ("discreet package delivery drugs", 1),
    ("contact for hidden deals", 1),

    # 🟢 Normal (VERY IMPORTANT - more data)
    ("good morning everyone", 0),
    ("had a great day at college", 0),
    ("watching movie with friends", 0),
    ("just finished my homework", 0),
    ("the weather is very nice today", 0),
    ("cooking dinner for my family", 0),
    ("happy birthday to my best friend", 0),
    ("going to gym now", 0),
    ("studying for exams tomorrow", 0),
    ("playing cricket with friends", 0),
    ("listening to music and relaxing", 0),
    ("attending online class now", 0),
    ("working on my final year project", 0),
    ("traveling to hometown this weekend", 0),
    ("shopping with my friends", 0),
    ("eating lunch at restaurant", 0),
    ("reading a book quietly", 0),
    ("going for a walk in park", 0),
    ("watching youtube videos", 0),
    ("learning new programming skills", 0),
    ("attending seminar in college", 0),
    ("preparing for presentation", 0),
    ("cleaning my room today", 0),
    ("talking with my parents", 0),
    ("enjoying holiday trip", 0)
]

df = pd.DataFrame(training_data, columns=['message', 'label'])

stemmer = PorterStemmer()
stop_words = set(stopwords.words('english'))

def preprocess(text):
    text = text.lower()
    tokens = text.split()
    tokens = [stemmer.stem(w) for w in tokens if w not in stop_words]
    return ' '.join(tokens)

df['cleaned'] = df['message'].apply(preprocess)

X = df['cleaned']
y = df['label']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

vectorizer = TfidfVectorizer()
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec  = vectorizer.transform(X_test)

model = MultinomialNB()
model.fit(X_train_vec, y_train)

y_pred = model.predict(X_test_vec)
print(classification_report(y_test, y_pred))

# Save model and vectorizer
with open('ml/model.pkl', 'wb') as f:
    pickle.dump({'model': model, 'vectorizer': vectorizer}, f)

print("Model saved to ml/model.pkl")