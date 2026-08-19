import pickle
import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from collections import defaultdict
import os

nltk.download('stopwords', quiet=True)

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model.pkl')

# Drug-related keyword list for scoring
DRUG_KEYWORDS = [
    'weed', 'cocaine', 'meth', 'heroin', 'xanax', 'mdma', 'coke',
    'plug', 'pack', 'score', 'dealer', 'selling', 'dope', 'stash',
    'blow', 'snow', 'bud', 'ganja', '420', 'smoke', 'pills', 'supply',
    'delivery', 'kush', 'hash', 'acid', 'shrooms', 'crystal'
    # direct drugs
    'weed', 'cocaine', 'meth', 'heroin', 'xanax', 'mdma', 'coke',

    # slang / indirect
    'plug', 'pack', 'dealer', 'dope', 'stash', 'stuff',

    # selling behavior
    'selling', 'sale', 'buy', 'cheap', 'bulk', 'supply',

    # delivery / hidden terms
    'delivery', 'discreet', 'secret', 'contact', 'dm',

    # suspicious patterns
    'deal', 'offers', 'product', 'available',
]


stemmer = PorterStemmer()
stop_words = set(stopwords.words('english'))

def preprocess(text):
    text = str(text).lower()
    tokens = text.split()
    tokens = [stemmer.stem(w) for w in tokens if w not in stop_words]
    return ' '.join(tokens)   # ✅ FIXED

def detect_keywords(text):
    text_lower = str(text).lower()
    return [kw for kw in DRUG_KEYWORDS if kw in text_lower]

def analyze_dataset(filepath):
    # Load model
    with open(MODEL_PATH, 'rb') as f:
        saved = pickle.load(f)
    model      = saved['model']
    vectorizer = saved['vectorizer']

    # Load dataset
    df = pd.read_csv(filepath)
    if 'username' not in df.columns or 'message' not in df.columns:
        raise ValueError("CSV must have 'username' and 'message' columns")

    df['cleaned']     = df['message'].apply(preprocess)
    df['keywords']    = df['message'].apply(detect_keywords)
    X_vec             = vectorizer.transform(df['cleaned'])
    df['prediction']  = model.predict(X_vec)
    df['probability'] = model.predict_proba(X_vec)[:, 1]

    # Aggregate per user
    user_data = defaultdict(lambda: {
        'total': 0, 'suspicious': 0,
        'keywords': set(), 'total_prob': 0.0
    })

    for _, row in df.iterrows():
        u = row['username']
        user_data[u]['total'] += 1
        if row['prediction'] == 1:
            user_data[u]['suspicious'] += 1
            user_data[u]['keywords'].update(row['keywords'])
        user_data[u]['total_prob'] += row['probability']

    suspicious_users = []
    for username, info in user_data.items():
        avg_prob    = info['total_prob'] / info['total']
        keyword_ratio = info['suspicious'] / info['total']
        risk_score  = int(min(100, (avg_prob * 60 + keyword_ratio * 40)))

        if risk_score >= 75:
            suspicious_users.append({
                'username':         username,
                'risk_score':       risk_score,
                'suspicious_count': info['suspicious'],
                'total_messages':   info['total'],
                'keywords':         list(info['keywords'])
            })

    suspicious_users.sort(key=lambda x: x['risk_score'], reverse=True)

    return {
        'total_messages':   len(df),
        'suspicious_count': int(df['prediction'].sum()),
        'suspicious_users': suspicious_users
    }