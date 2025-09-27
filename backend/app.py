# # app.py
# from flask import Flask, request, jsonify, send_file
# import os
# from werkzeug.utils import secure_filename
# from data_validation import validate_dataset
# from run_newdata import process_new_data_flask  # updated import

# app = Flask(__name__)

# # ------------------------------
# # Config
# # ------------------------------
# UPLOAD_FOLDER = "uploads"
# RESULTS_FOLDER = "results"
# ALLOWED_EXTENSIONS = {"csv"}

# os.makedirs(UPLOAD_FOLDER, exist_ok=True)
# os.makedirs(RESULTS_FOLDER, exist_ok=True)

# app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
# app.config["RESULTS_FOLDER"] = RESULTS_FOLDER

# def allowed_file(filename):
#     return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
# @app.route("/", methods=["GET"])
# def home():
#     return "TESTING - If you see this, the file is correct."
# @app.route("/test-upload", methods=["POST"])
# def test_upload():
#     return {"message": "POST route is working!"}

# # ------------------------------
# # 1️⃣ Upload & Validate CSV
# # ------------------------------
# @app.route("/upload", methods=["POST"])
# def upload_file():
#     if "file" not in request.files:
#         return jsonify({"error": "No file part"}), 400

#     file = request.files["file"]
#     if file.filename == "":
#         return jsonify({"error": "No selected file"}), 400

#     if file and allowed_file(file.filename):
#         filename = secure_filename(file.filename)
#         file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
#         file.save(file_path)

#         # Validate dataset
#         validation_result = validate_dataset(file_path)
#         validated_path = validation_result["validated_file_path"]

#         return jsonify({
#             "message": "File uploaded and validated successfully",
#             "validated_file": validated_path,
#             "logs": validation_result["logs"],
#             "missing_columns_added": validation_result["missing_columns_added"],
#             "extra_columns_removed": validation_result["extra_columns_removed"],
#             "rows": validation_result["rows"],
#             "columns": validation_result["columns"]
#         })

#     return jsonify({"error": "Invalid file type"}), 400

# # ------------------------------
# # 2️⃣ Run Predictions
# # ------------------------------
# @app.route("/predict", methods=["POST"])
# def predict():
#     if "file" not in request.files:
#         return jsonify({"error": "No file part"}), 400

#     file = request.files["file"]
#     if file.filename == "":
#         return jsonify({"error": "No selected file"}), 400

#     if file and allowed_file(file.filename):
#         filename = secure_filename(file.filename)
#         file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
#         file.save(file_path)

#         # Validate before predicting
#         validation_result = validate_dataset(file_path)
#         validated_path = validation_result["validated_file_path"]

#         # Run prediction using updated function
#         prediction_result = process_new_data_flask(validated_path)

#         return jsonify({
#             "message": "Prediction completed successfully",
#             "results_csv": prediction_result["results_csv"],
#             "plots": prediction_result["plots"],
#             "logs": prediction_result["logs"],
#             "num_rows": prediction_result["num_rows"]
#         })

#     return jsonify({"error": "Invalid file type"}), 400

# # ------------------------------
# # 3️⃣ Download File (Optional)
# # ------------------------------
# @app.route("/download/<path:filename>", methods=["GET"])
# def download_file(filename):
#     file_path = os.path.join(app.config["RESULTS_FOLDER"], filename)
#     if os.path.exists(file_path):
#         return send_file(file_path, as_attachment=True)
#     else:
#         return jsonify({"error": "File not found"}), 404

# # ------------------------------
# # Run Flask server
# # ------------------------------
# if __name__ == "__main__":
#     app.run(debug=True, port=5000)
# app.py (Updated with Fix)

# from flask import Flask, request, jsonify, send_file ,send_from_directory
# from flask_cors import CORS # Ensure CORS is imported
# import os
# from werkzeug.utils import secure_filename
# from data_validation import validate_dataset
# from run_newdata import process_new_data_flask

# app = Flask(__name__)
# CORS(app) # Enable CORS for your frontend to communicate with the backend

# # ------------------------------
# # Config
# # ------------------------------
# UPLOAD_FOLDER = "uploads"
# RESULTS_FOLDER = "results"
# ALLOWED_EXTENSIONS = {"csv"}

# os.makedirs(UPLOAD_FOLDER, exist_ok=True)
# os.makedirs(RESULTS_FOLDER, exist_ok=True)

# app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
# app.config["RESULTS_FOLDER"] = RESULTS_FOLDER

# def allowed_file(filename):
#     return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# # ... (keep your other routes like /upload if you still use them) ...

# # ------------------------------
# # 2️⃣ Run Predictions (Corrected)
# # ------------------------------
# @app.route("/predict", methods=["POST"])
# def predict():
#     if "file" not in request.files:
#         return jsonify({"error": "No file part"}), 400

#     file = request.files["file"]
#     if file.filename == "":
#         return jsonify({"error": "No selected file"}), 400

#     if file and allowed_file(file.filename):
#         filename = secure_filename(file.filename)
#         file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
#         file.save(file_path)

#         # Validate before predicting
#         validation_result = validate_dataset(file_path)
#         if "error" in validation_result:
#              return jsonify({"error": validation_result["error"]}), 400
#         validated_path = validation_result["validated_file_path"]

#         # Run prediction using the updated function
#         prediction_result = process_new_data_flask(validated_path)

#         # Check if an error occurred during the prediction process
#         if "error" in prediction_result:
#             return jsonify({"error": prediction_result["error"]}), 500

#         # FIX: Directly return the entire result from the processing script.
#         # This new result has the 'dashboard_data' key that the frontend expects.
#         return jsonify(prediction_result)

#     return jsonify({"error": "Invalid file type"}), 400


# # ... (keep your other routes and the main run block) ...
# if __name__ == "__main__":
#     app.run(debug=True, port=5000)

import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Import the main processing function from your other script
from run_newdata import process_new_data_flask

# ==============================
# FLASK APP CONFIGURATION
# ==============================
app = Flask(__name__)
CORS(app)  # Enable Cross-Origin Resource Sharing

# Configure a folder to temporarily store uploaded files
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ==============================
# PREDICTION ENDPOINT
# ==============================
@app.route('/predict', methods=['POST'])
def predict():
    """
    Handles file upload, triggers the prediction pipeline,
    and returns the analysis results.
    """
    # Check if a file was sent in the request
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400
    
    file = request.files['file']

    # Check if the user selected a file
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    if file:
        # Secure the filename to prevent security issues
        filename = secure_filename(file.filename)
        # Save the uploaded file to the configured folder
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        # Call the main processing function from run_newdata.py
        # This function handles loading models, preprocessing, and prediction
        result = process_new_data_flask(file_path)

        # Return the JSON response from the processing function
        return jsonify(result)

    return jsonify({"error": "An unknown error occurred"}), 500


# =================================================
# NEW: FILE DOWNLOAD ENDPOINT
# =================================================
@app.route('/download', methods=['GET'])
def download_file():
    """
    Serves a file from the results directory for download.
    Expects a 'file_path' query parameter (e.g., /download?file_path=results/2025-09-26_22-10-15/predictions_results.csv).
    """
    file_path = request.args.get('file_path')
    if not file_path:
        return jsonify({"error": "No file path specified."}), 400

    try:
        # --- Security Check ---
        # Get the absolute path of the requested file and the project's root directory.
        # This prevents users from accessing files outside the project folder (directory traversal attack).
        project_root = os.path.abspath(os.path.dirname(__file__))
        abs_path = os.path.abspath(file_path)

        if not abs_path.startswith(project_root):
            return jsonify({"error": "Access denied. You cannot access files outside the project directory."}), 403

        # Safely split the path into its directory and filename
        directory = os.path.dirname(abs_path)
        filename = os.path.basename(abs_path)
        
        # Use Flask's send_from_directory to securely serve the file.
        # 'as_attachment=True' prompts the browser to download the file.
        return send_from_directory(directory, filename, as_attachment=True)
        
    except FileNotFoundError:
        return jsonify({"error": "File not found at the specified path."}), 404
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {str(e)}"}), 500


# ==============================
# MAIN EXECUTION
# ==============================
if __name__ == '__main__':
    app.run(debug=True, port=5000)
