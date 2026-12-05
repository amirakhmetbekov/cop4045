# Homework 4 - Problem 4
# Miniature Effect
# Amir Akhmetbekov

import numpy as np
import matplotlib.pyplot as plt
from image_blur import image_load, image_save, img_blur


# Part A - Apply the miniature effect
def img_miniature(img, blur_sizes=(25, 13, 5, 1, 5, 13, 25)):
    height, width, _ = img.shape
    result = img.copy()

    # Divide the image into horizontal zones
    boundaries = np.linspace(
        0, height, len(blur_sizes) + 1, dtype=int
    )

    for i, size in enumerate(blur_sizes):
        start = boundaries[i]
        end = boundaries[i + 1]

        # Keep the focus zone unchanged
        if size == 1 or start == end:
            continue

        radius = size // 2

        # Add padding to prevent dark edges
        padded = np.pad(
            img,
            ((radius, radius), (radius, radius), (0, 0)),
            mode="edge"
        )

        section = padded[start:end + 2 * radius, :, :]

        # Create the blurring weight matrix
        weights = np.ones((size, size))

        # Apply the provided blurring function
        blurred = img_blur(section, weights)

        # Copy the blurred section into the result
        result[start:end, :, :] = blurred[
            radius:radius + end - start,
            radius:radius + width,
            :
        ]

    return result


# Part B - Load, process, save and display the image
def main():
    filename = "Grand_Teton-800-480.jpg"
    output_filename = "Grand_Teton_miniature.png"

    img = image_load(filename)

    miniature = img_miniature(img)

    image_save(output_filename, miniature)

    print("Original image:", filename)
    print("Original shape:", img.shape)
    print("Modified shape:", miniature.shape)
    print("Miniature image saved as:", output_filename)

    # Display the original and modified images
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    axes[0].imshow(img)
    axes[0].set_title("Original Image")
    axes[0].axis("off")

    axes[1].imshow(miniature)
    axes[1].set_title("Miniature Effect")
    axes[1].axis("off")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
