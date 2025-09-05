from flask import Flask, render_template, request, jsonify, session
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import pickle
import os
import requests
import json

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Cấu hình API keys
GEMINI_API_KEY = "keykey"
OPENAI_API_KEY = "key"

# Danh sách triệu chứng mẫu
SYMPTOMS = [
    'sốt', 'ho', 'khó thở', 'mệt mỏi', 'đau đầu', 'đau cơ', 'buồn nôn',
    'tiêu chảy', 'đau bụng', 'chóng mặt', 'mất vị giác', 'mất khứu giác',
    'đau họng', 'sổ mũi', 'ngứa ngáy', 'phát ban', 'đau ngực', 'tim đập nhanh'
]

# Danh sách bệnh mẫu
DISEASES = ['Cảm lạnh', 'Cúm', 'COVID-19', 'Viêm phổi', 'Dị ứng', 'Stress']

class MedicalDiagnosisModels:
    def __init__(self):
        self.models = {}
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def generate_sample_data(self, n_samples=1000):
        """Tạo dữ liệu mẫu cho training"""
        np.random.seed(42)
        
        # Tạo dữ liệu triệu chứng ngẫu nhiên
        X = np.random.randint(0, 2, size=(n_samples, len(SYMPTOMS)))
        
        # Tạo nhãn dựa trên logic đơn giản
        y = []
        for sample in X:
            if sample[0] and sample[1] and sample[11]:  # sốt + ho + mất khứu giác
                y.append(2)  # COVID-19
            elif sample[0] and sample[1] and sample[4]:  # sốt + ho + đau đầu
                y.append(1)  # Cúm
            elif sample[1] and sample[13]:  # ho + sổ mũi
                y.append(0)  # Cảm lạnh
            elif sample[2] and sample[16]:  # khó thở + đau ngực
                y.append(3)  # Viêm phổi
            elif sample[14] and sample[15]:  # ngứa ngáy + phát ban
                y.append(4)  # Dị ứng
            else:
                y.append(5)  # Stress
                
        return X, np.array(y)
    
    def train_models(self):
        """Training các models"""
        X, y = self.generate_sample_data()
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Chuẩn hóa dữ liệu
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Neural Network
        self.models['neural_network'] = MLPClassifier(
            hidden_layer_sizes=(100, 50),
            max_iter=1000,
            random_state=42
        )
        self.models['neural_network'].fit(X_train_scaled, y_train)
        
        # Random Forest
        self.models['random_forest'] = RandomForestClassifier(
            n_estimators=100,
            random_state=42
        )
        self.models['random_forest'].fit(X_train, y_train)
        
        # XGBoost
        self.models['xgboost'] = XGBClassifier(
            n_estimators=100,
            random_state=42
        )
        self.models['xgboost'].fit(X_train, y_train)
        
        self.is_trained = True
        
    def predict(self, symptoms_vector, model_name):
        """Dự đoán bệnh"""
        if not self.is_trained:
            self.train_models()
            
        if model_name == 'neural_network':
            symptoms_scaled = self.scaler.transform([symptoms_vector])
            prediction = self.models[model_name].predict(symptoms_scaled)[0]
            probabilities = self.models[model_name].predict_proba(symptoms_scaled)[0]
        else:
            prediction = self.models[model_name].predict([symptoms_vector])[0]
            probabilities = self.models[model_name].predict_proba([symptoms_vector])[0]
            
        return prediction, probabilities

# Khởi tạo models
diagnosis_models = MedicalDiagnosisModels()

class AIChat:
    @staticmethod
    def chat_with_gemini(message):
        """Chat với Gemini API"""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={GEMINI_API_KEY}"
        
        headers = {
            'Content-Type': 'application/json',
        }
        
        data = {
            "contents": [{
                "parts": [{
                    "text": f"Bạn là một trợ lý y tế AI. Hãy trả lời câu hỏi sau một cách chính xác và hữu ích: {message}"
                }]
            }]
        }
        
        try:
            response = requests.post(url, headers=headers, json=data)
            if response.status_code == 200:
                result = response.json()
                return result['candidates'][0]['content']['parts'][0]['text']
            else:
                return "Xin lỗi, tôi không thể trả lời câu hỏi này lúc này."
        except Exception as e:
            return f"Lỗi khi kết nối với AI: {str(e)}"
    
    @staticmethod
    def chat_with_openai(message):
        """Chat với OpenAI API"""
        url = "https://api.openai.com/v1/chat/completions"
        
        headers = {
            'Authorization': f'Bearer {OPENAI_API_KEY}',
            'Content-Type': 'application/json',
        }
        
        data = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": "Bạn là một trợ lý y tế AI chuyên nghiệp."},
                {"role": "user", "content": message}
            ],
            "max_tokens": 500
        }
        
        try:
            response = requests.post(url, headers=headers, json=data)
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                return "Xin lỗi, tôi không thể trả lời câu hỏi này lúc này."
        except Exception as e:
            return f"Lỗi khi kết nối với AI: {str(e)}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/diagnosis')
def diagnosis():
    return render_template('diagnosis.html', symptoms=SYMPTOMS)

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        selected_symptoms = data.get('symptoms', [])
        model_name = data.get('model', 'random_forest')
        
        # Tạo vector triệu chứng (1 nếu có, 0 nếu không)
        symptoms_vector = [1 if symptom in selected_symptoms else 0 for symptom in SYMPTOMS]
        
        # Dự đoán
        prediction, probabilities = diagnosis_models.predict(symptoms_vector, model_name)
        
        # Tạo kết quả
        result = {
            'predicted_disease': DISEASES[prediction],
            'probabilities': {
                DISEASES[i]: float(prob) for i, prob in enumerate(probabilities)
            },
            'model_used': model_name
        }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/chat')
def chat():
    return render_template('chat.html')

@app.route('/chat_ai', methods=['POST'])
def chat_ai():
    try:
        data = request.json
        message = data.get('message', '')
        ai_provider = data.get('provider', 'gemini')
        
        if ai_provider == 'gemini':
            response = AIChat.chat_with_gemini(message)
        elif ai_provider == 'openai':
            response = AIChat.chat_with_openai(message)
        else:
            response = "Nhà cung cấp AI không được hỗ trợ."
        
        return jsonify({'response': response})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)