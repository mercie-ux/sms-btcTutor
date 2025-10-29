from flask import Flask, request, Response
from dotenv import load_dotenv
import os
import google.generativeai as genai

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel("gemini-flash-1.5")

@app.route('/ussd', methods=['POST'])
def ussd():
    text = request.form.get('text', '')
    session_id = request.form.get('sessionId', '')
    phone_number = request.form.get('phoneNumber', '')

    # Split user input (USSD uses * to separate steps)
    steps = text.split('*')
    response = ""

    if text == "":
        response = "CON Welcome to Bitcoin Academy\n"
        response += "1. What is Bitcoin?\n"
        response += "2. How to Save in Bitcoin\n"
        response += "3. Bitcoin Myths\n"
        response += "4. Ask AI Assistant"
    elif text == "1":
        response = "END Bitcoin is a decentralized digital currency that operates without banks or intermediaries."
    elif text == "2":
        response = "END You can save Bitcoin using non-custodial wallets like Muun, BlueWallet, or Phoenix."
    elif text == "3":
        response = "END Myth: Bitcoin is anonymous.\nTruth: Bitcoin is pseudonymous — transactions are traceable on-chain."
    elif steps[0] == "4":
        if len(steps) == 1:
            response = "CON Ask me any Bitcoin question:"
        else:
            user_question = " ".join(steps[1:])
            prompt = f"Explain this simply to a beginner in Bitcoin: {user_question}"
            try:
                result = model.generate_content(prompt)
                ai_response = result.text
                response = f"END {ai_response[:1600]}"  # Limit length for USSD
            except Exception as e:
                response = f"END Sorry, something went wrong: {str(e)}"
    else:
        response = "END Invalid choice. Please try again."

    return Response(response, mimetype="text/plain")

if __name__ == '__main__':
    port = int(os.getenv("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
