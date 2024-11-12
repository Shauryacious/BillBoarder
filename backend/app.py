from flask import Flask, request, jsonify
from flask_cors import CORS  # Import CORS
import cv2
import numpy as np
import io
import base64
from PIL import Image

app = Flask(__name__)
CORS(app)  # Apply CORS to the app

def find_billboard(image):
    # Convert the image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Threshold the image to get only white regions
    _, thresholded = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY)

    # Find contours in the thresholded image
    contours, _ = cv2.findContours(thresholded, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Variable to store the largest white rectangle found
    largest_rectangle = None
    max_area = 0

    # Loop over all contours
    for contour in contours:
        # Approximate the contour to a polygon
        approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)

        # Check if the approximated contour has 4 points (rectangle) and is convex
        if len(approx) == 4 and cv2.isContourConvex(approx):
            # Calculate the area of the contour
            area = cv2.contourArea(contour)

            # Update largest rectangle if this one is bigger and appears white
            if area > max_area:
                mask = np.zeros_like(gray)
                cv2.drawContours(mask, [approx], -1, 255, thickness=cv2.FILLED)
                mean_val = cv2.mean(gray, mask=mask)[0]
                
                # Check if the contour area is white enough
                if mean_val > 240:  # Mean intensity for white
                    max_area = area
                    largest_rectangle = approx

    # If a white rectangle was found
    min_key = None
    if largest_rectangle is not None:
        # Draw the rectangle on the original image
        cv2.drawContours(image, [largest_rectangle], -1, (0, 255, 0), 3)

        # Calculate width and height using bounding rectangle
        x, y, w, h = cv2.boundingRect(largest_rectangle)

        # Possible billboard sizes with their width-to-height ratios
        possible_sizes = {
            "2x6": 1 / 3,
            "2x4": 1 / 2,
            "4x4": 1,
            "4x7": 4 / 7
        }

        # Calculate the aspect ratio of the detected rectangle
        ratio = min(w, h) / max(w, h)

        # Find the closest matching size ratio
        min_dis = abs(ratio - possible_sizes["2x6"])
        min_key = "2x6"

        for key in possible_sizes.keys():
            if abs(ratio - possible_sizes[key]) < min_dis:
                min_dis = abs(ratio - possible_sizes[key])
                min_key = key

        # Show the min_key text on the image
        cv2.putText(image, f"Size: {min_key}", (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    return image, min_key

@app.route('/process_image', methods=['POST'])
def process_image():
    if 'image' not in request.json:
        return jsonify({"error": "No image data found in the request"}), 400

    # Decode the base64 image
    image_data = request.json['image']
    image_bytes = base64.b64decode(image_data)
    image = np.array(Image.open(io.BytesIO(image_bytes)))

    # Convert the image to OpenCV format (BGR)
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    # Process the image
    processed_image, min_key = find_billboard(image)

    # Convert the processed image back to base64
    _, buffer = cv2.imencode('.jpg', processed_image)
    img_base64 = base64.b64encode(buffer).decode('utf-8')

    # Send the modified image and the min_key as response in JSON format
    return jsonify({"image": img_base64, "size": min_key})

if __name__ == '__main__':
    app.run(host='0.0.0.0',port=5000)
