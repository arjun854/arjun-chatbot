import os
import pandas as pd
from flask import Flask, request, jsonify, render_template
import nltk
from nltk.stem.lancaster import LancasterStemmer

# Initialize the Flask app
app = Flask(__name__)

# Directory containing CSV files
CSV_DIR = "csv_files/Women & Child Development Department.csv"

# Initialize tools
stemmer = LancasterStemmer()

# Helper function to clean sentences
def cleanup(sentence):
    word_tok = nltk.word_tokenize(sentence)
    stemmed_words = [stemmer.stem(w) for w in word_tok]
    return " ".join(stemmed_words)

# Load all available CSV files from the 'csv_files' directory
csv_files = [f for f in os.listdir(CSV_DIR) if f.endswith('.csv')]
loaded_data = None  # To store the data selected by the user
questions = []  # To store the questions from the selected file
available_classes = []  # To store unique class names from the selected file

# Normalize text (case-insensitive and strip extra spaces)
def normalize_text(text):
    return text.strip().lower()

# Route for the main UI
@app.route("/")
def home():
    # List all CSV files in the directory without extensions
    csv_files_display = [os.path.splitext(f)[0] for f in csv_files]
    return render_template("index.html", files=csv_files_display)

# Route to handle user interactions
@app.route("/chat", methods=["POST"])
def chat():
    global loaded_data, questions, available_classes

    # Get user input and current state
    user_input = request.form["user_input"].strip().lower()
    current_index = int(request.form["current_index"])

    # If the user hasn't selected a file, prompt them to select one
    if loaded_data is None:
        try:
            file_index = int(user_input) - 1
            if 0 <= file_index < len(csv_files):
                selected_file = os.path.join(CSV_DIR, csv_files[file_index])
                loaded_data = pd.read_csv(selected_file)

                # Ensure the required columns are present
                if "Question" not in loaded_data.columns or "Answer" not in loaded_data.columns:
                    return jsonify({
                        "response": "The selected file is missing required columns ('Question' and 'Answer'). Please select another file.",
                        "questions": [],
                        "current_index": 0
                    })

                # Extract unique class names from the 'Class' column if available
                if "Class" in loaded_data.columns:
                    available_classes = loaded_data["Class"].dropna().unique().tolist()

                if not available_classes:
                    # If no classes are available, populate questions directly from the data
                    questions = loaded_data["Question"].tolist()
                    return jsonify({
                        "response": "You are almost done. Here are some questions:",
                        "questions": questions[:5],  # Show the first 5 questions
                        "current_index": 0
                    })

                # Normalize and send class options to the user
                normalized_classes = [normalize_text(c) for c in available_classes]
                return jsonify({
                    "response": "How can I help you? Please choose a related information.",
                    "questions": [],
                    "current_index": 0,
                    "classes": normalized_classes
                })

            else:
                return jsonify({
                    "response": f"Invalid selection. Please choose a number between 1 and {len(csv_files)}.",
                    "questions": [],
                    "current_index": 0
                })
        except ValueError:
            return jsonify({
                "response": "Please type a valid number corresponding to your choice.",
                "questions": [],
                "current_index": 0
            })

    # If a class has been selected, filter questions based on the selected class
    if available_classes:
        # Normalize user input before matching
        normalized_user_input = normalize_text(user_input)
        if normalized_user_input in [normalize_text(c) for c in available_classes]:
            filtered_data = loaded_data[loaded_data["Class"].apply(normalize_text) == normalized_user_input]
            questions = filtered_data["Question"].tolist()
            return jsonify({
                "response": "You are almost done. Here are some questions you may have:",
                "questions": questions[:5],  # Show the first 5 questions
                "current_index": 0
            })

    # If the user has already selected a file and class, process the question request
    if user_input == "more":
        current_index += 5
        if current_index >= len(questions):
            return jsonify({
                "response": "No more questions available.",
                "questions": [],
                "current_index": current_index
            })
        return jsonify({
            "response": "Here are more questions you may be asking:",
            "questions": questions[current_index:current_index + 5],
            "current_index": current_index
        })

    if user_input.isdigit():
        question_number = int(user_input)
        # Ensure the question number is valid
        if 1 <= question_number <= min(5, len(questions) - current_index):
            # Fetch the question and answer directly from the questions list
            question_selected = questions[current_index + question_number - 1]
            answer = loaded_data[loaded_data["Question"] == question_selected]["Answer"].iloc[0]
            return jsonify({
                "response": f"Answer to your question: {answer}",
                "questions": [],  # No additional questions in this response
                "current_index": current_index
            })
        else:
            return jsonify({
                "response": "Invalid selection. Please choose a number between 1 and 5.",
                "questions": questions[current_index:current_index + 5],
                "current_index": current_index
            })

    if user_input == "quit":
        loaded_data = None  # Reset for a new session
        return jsonify({
            "response": "Thank you for using the chatbot. Goodbye!",
            "questions": [],
            "current_index": 0,
            "deactivate": True,
            "exit": True   
        })

    return jsonify({
        "response": "Invalid input. Please type a number, 'more', or 'quit'.",
        "questions": questions[current_index:current_index + 5],
        "current_index": current_index
    })

if __name__ == "__main__":
    nltk.download("punkt")
    app.run(debug=True)
