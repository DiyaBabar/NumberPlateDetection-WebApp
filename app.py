
from flask import Flask, render_template, request, url_for
from werkzeug.utils import secure_filename
from detection import detect_number_plate
from database import save_detection, get_all_detections
import os
import uuid

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/", methods=["GET", "POST"])
def index():
    original_image = None
    processed_image = None
    result = None
    error = None

    if request.method == "POST":

        if "file" not in request.files:
            error = "Please select an image."

        else:
            file = request.files["file"]

            if not file or file.filename == "":
                error = "Please select an image first."

            elif not allowed_file(file.filename):
                error = "Only JPG, JPEG and PNG files are supported."

            else:
                try:
                    extension = secure_filename(file.filename).rsplit(".", 1)[1].lower()
                    unique_id = uuid.uuid4().hex

                    input_filename = f"{unique_id}_original.{extension}"
                    output_filename = f"{unique_id}_processed.jpg"

                    input_path = os.path.join(
                        UPLOAD_FOLDER, input_filename
                    )

                    output_path = os.path.join(
                        UPLOAD_FOLDER, output_filename
                    )

                    file.save(input_path)

                    original_image = url_for(
                        "static",
                        filename=f"uploads/{input_filename}"
                    )

                    recognized_text, success, message = detect_number_plate(
                        input_path, output_path
                    )

                    if os.path.exists(output_path):
                        processed_image = url_for(
                            "static",
                            filename=f"uploads/{output_filename}"
                        )

                    if recognized_text:
                        result = recognized_text
                    else:
                        result = "Text not confidently recognized"

                    # Save detection result in SQLite database
                    status = (
                        "Success"
                        if recognized_text and success
                        else "Not recognized"
                    )

                    try:
                        save_detection(
                            input_filename,
                            recognized_text or "",
                            status
                        )
                    except Exception:
                        app.logger.exception(
                            "Could not save detection history"
                        )

                    if not success or message:
                        error = message

                except Exception:
                    app.logger.exception("Number plate processing failed")
                    error = (
                        "An error occurred while processing the image. "
                        "Please check the terminal for details."
                    )

    return render_template(
        "index.html",
        original_image=original_image,
        processed_image=processed_image,
        result=result,
        error=error
    )


@app.route("/history")
def history():
    try:
        records = get_all_detections()
        return render_template("history.html", records=records)
    except Exception:
        app.logger.exception("Could not load detection history")
        return "Unable to load detection history. Check the terminal."


@app.errorhandler(413)
def file_too_large(error):
    return render_template(
        "index.html",
        error="Image is too large. Maximum file size is 10 MB."
    ), 413


if __name__ == "__main__":
    print("Starting Number Plate Detection Website...")
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )
