# Homework 4 - Problem 3
# Fade to Black and White
# Amir Akhmetbekov

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation


def image_load(filename):
    return plt.imread(filename)


# Part A - Convert color image to grayscale
def convert_bw(img):
    gray = np.mean(img, axis=2, keepdims=True).astype(np.uint8)

    return np.broadcast_to(gray, img.shape).copy()


# Part B - Image transition generator
def image_gen(filename, steps=30):
    img1 = image_load(filename)
    img2 = convert_bw(img1)

    # Transition from color to grayscale and back
    svalues = np.hstack([
        np.linspace(0.0, 1.0, steps),
        np.linspace(1.0, 0.0, steps)
    ])

    # Generate intermediate frames
    images = [
        np.uint8(np.rint(img1 * (1.0 - s) + img2 * s))
        for s in svalues
    ]

    # Repeat the animation continuously
    while True:
        for img in images:
            yield img


# Part C - Display the animation
def main():
    filename = "Grand_Teton-800-480.jpg"

    fig = plt.figure()

    im = plt.imshow(
        image_load(filename),
        interpolation='none',
        animated=False
    )

    imggen = image_gen(filename, steps=30)

    def updatefig(*args):
        img_array = next(imggen)
        im.set_array(img_array)
        return (im,)

    ani = animation.FuncAnimation(
        fig,
        updatefig,
        interval=60,
        blit=False,
        cache_frame_data=False
    )

    plt.title("Color to Black and White and Back")
    plt.show()


if __name__ == "__main__":
    main()