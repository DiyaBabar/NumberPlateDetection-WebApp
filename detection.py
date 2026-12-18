
import cv2
import numpy as np
import easyocr
import os

# EasyOCR will load only when required
reader = None


def get_reader():
    global reader

    if reader is None:
        print("Loading EasyOCR model...")

        reader = easyocr.Reader(
            ["en"],
            gpu=False,
            verbose=False
        )

        print("EasyOCR loaded successfully!")

    return reader


def preprocess(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    enlarged = cv2.resize(
        gray,
        None,
        fx=2,
        fy=2,
        interpolation=cv2.INTER_CUBIC
    )

    enhanced = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    ).apply(enlarged)

    return [enlarged, enhanced]


def recognize_text(image):
    best_text = ""
    best_confidence = 0.0

    # Load OCR only when recognition is needed
    ocr_reader = get_reader()

    for version in preprocess(image):

        results = ocr_reader.readtext(
            version,
            detail=1,
            paragraph=False,
            allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        )

        if not results:
            continue

        results.sort(
            key=lambda item: min(point[0] for point in item[0])
        )

        text = "".join(
            item[1].replace(" ", "").upper()
            for item in results
        )

        confidence = sum(
            item[2] for item in results
        ) / len(results)

        if text and confidence > best_confidence:
            best_text = text
            best_confidence = confidence

    return best_text, best_confidence


def detect_number_plate(image_path, output_path):

    print("Reading image...")

    image = cv2.imread(image_path)

    if image is None:
        return "", False, "Unable to read uploaded image."

    height, width = image.shape[:2]

    # Resize large images to reduce processing memory
    if width > 1200:

        scale = 1200 / width

        image = cv2.resize(
            image,
            (int(width * scale), int(height * scale)),
            interpolation=cv2.INTER_AREA
        )

    display_image = image.copy()

    print("Finding possible number plates...")

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    filtered = cv2.bilateralFilter(
        gray,
        9,
        75,
        75
    )

    edges = cv2.Canny(
        filtered,
        50,
        180
    )

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_LIST,
        cv2.CHAIN_APPROX_SIMPLE
    )

    contours = sorted(
        contours,
        key=cv2.contourArea,
        reverse=True
    )[:35]

    candidates = []

    for contour in contours:

        x, y, w, h = cv2.boundingRect(contour)

        if h == 0:
            continue

        ratio = w / float(h)
        area = w * h

        if 1.5 <= ratio <= 7 and area >= 500:
            candidates.append((x, y, w, h))

        if len(candidates) >= 5:
            break

    print("Candidates found:", len(candidates))

    best_text = ""
    best_confidence = 0.0
    best_box = None
    best_crop = None

    for index, (x, y, w, h) in enumerate(candidates):

        print("Processing candidate:", index + 1)

        px = int(w * 0.08)
        py = int(h * 0.20)

        x1 = max(0, x - px)
        y1 = max(0, y - py)

        x2 = min(image.shape[1], x + w + px)
        y2 = min(image.shape[0], y + h + py)

        crop = image[y1:y2, x1:x2]

        if crop.size == 0:
            continue

        text, confidence = recognize_text(crop)

        print(
            "Recognized:", text,
            "Confidence:", confidence
        )

        if text and confidence > best_confidence:

            best_text = text
            best_confidence = confidence
            best_box = (x, y, w, h)
            best_crop = crop.copy()

    if best_box is not None:

        x, y, w, h = best_box

        cv2.rectangle(
            display_image,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            3
        )

    if best_text:

        cv2.putText(
            display_image,
            best_text,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

    output_directory = os.path.dirname(output_path)

    if output_directory:
        os.makedirs(
            output_directory,
            exist_ok=True
        )

    if not cv2.imwrite(output_path, display_image):
        return "", False, "Unable to save processed image."

    if best_crop is not None:

        crop_path = (
            os.path.splitext(output_path)[0]
            + "_crop.jpg"
        )

        cv2.imwrite(crop_path, best_crop)

    print("Processing completed.")

    if best_text and best_confidence >= 0.20:
        return best_text, True, None

    return (
        "",
        True,
        "Plate detected, but characters could not be recognized."
    )
