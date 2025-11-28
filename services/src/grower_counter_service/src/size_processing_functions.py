
import cv2
import numpy as np


# Function to mask everything outside the bounding boxes
def mask_outside_bounding_boxes(image: np.ndarray, bounding_boxes: list) -> np.ndarray:
    # Create a mask to keep the area inside the bounding boxes
    mask = np.zeros(image.shape[:2], dtype=np.uint8)

    # Fill the mask with white (255) inside each bounding box
    for box in bounding_boxes:
        x1, y1, x2, y2 = map(int, box)
        cv2.rectangle(mask, (x1, y1), (x2, y2), 255, -1)

    # Apply the mask to the image (keeping only the area inside the bounding boxes)
    result_image = cv2.bitwise_and(image, image, mask=mask)

    return result_image


# Function to process and convert non-ascending RGB pixels to black
def convert_non_ascending_rgb_to_black(image: np.ndarray) -> np.ndarray:
    # Split the image into blue, green, and red channels
    b, g, r = cv2.split(image)

    # Create a mask for where the RGB values are not ascending
    mask = (g >= r) | (b >= g) | ((r - b) / (g + b + r) < 0.15) | (r < 100)

    # Set the pixels where RGB is not ascending to black
    image[mask] = [0, 0, 0]

    return image


# Function to convert the processed image to binary based on a threshold
def convert_to_binary(image: np.ndarray, threshold_value: int = 5) -> np.ndarray:
    # Convert to grayscale
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Apply thresholding to get binary image
    _, binary_image = cv2.threshold(gray_image, threshold_value, 255, cv2.THRESH_BINARY)

    # Convert the single-channel binary image to 3-channel
    binary_image = cv2.cvtColor(binary_image, cv2.COLOR_GRAY2BGR)

    return binary_image


def horizontal_masking(matrix, threshold):
    groups = np.cumsum(matrix == 0, axis=1)
    max_value = np.max(groups)
    counts = np.zeros((groups.shape[0], max_value + 1), dtype=int)
    for row_idx in range(groups.shape[0]):
        counts[row_idx, :] = np.bincount(groups[row_idx], minlength=max_value + 1)
    mask = counts < threshold
    mask_expanded = mask[np.arange(matrix.shape[0])[:, None], groups]
    return mask_expanded


def full_masking(matrix, threshold=30):
    horizontal_mask = horizontal_masking(matrix, threshold)
    vertical_mask = np.transpose(horizontal_masking(np.transpose(matrix), threshold))
    full_mask = np.logical_or(horizontal_mask, vertical_mask)
    return full_mask


def draw_contours_entire_image(
    image: np.ndarray, min_area_threshold: int = 5000, max_area_threshold: int = 50000, solidity_threshold: float = 0.85
) -> tuple[list[tuple[int, int]], list[float]]:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    contour_sizes = []
    contour_centers = []

    for contour in contours:
        contour_area = cv2.contourArea(contour)
        hull = cv2.convexHull(contour)
        hull_area = cv2.contourArea(hull)
        solidity = contour_area / hull_area if hull_area > 0 else 0

        if (min_area_threshold < contour_area < max_area_threshold) and (solidity > solidity_threshold):
            moments = cv2.moments(contour)
            cx = int(moments["m10"] / moments["m00"])
            cy = int(moments["m01"] / moments["m00"])
            contour_centers.append((cx, cy))
            contour_sizes.append(contour_area)

    return contour_centers, contour_sizes
