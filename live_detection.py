import pickle

# Load trained model
model = pickle.load(open("phishing_model.pkl", "rb"))
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))

print("\n🔴 Live Phishing Detection Started")
print("Type an email (or 'exit' to stop)\n")

while True:
    email = input("📩 Incoming Email: ")

    if email.lower() == "exit":
        print("\n✅ Detection stopped.")
        break

    email_vec = vectorizer.transform([email])
    prediction = model.predict(email_vec)[0]
    confidence = model.predict_proba(email_vec)[0]

    if prediction == 1:
        print(f"⚠️  PHISHING EMAIL DETECTED! (Confidence: {confidence[1]:.2%})\n")
    else:
        print(f"✅ Legitimate Email (Confidence: {confidence[0]:.2%})\n")
