import numpy as np
import cv2

def generate_checkerboard(cols=9, rows=6, square_size_px=50, output_file="checkerboard.png"):
    """
    Generates a checkerboard pattern for camera calibration.
    
    cols: number of inner corners horizontally
    rows: number of inner corners vertically
    square_size_px: size of each square in pixels
    output_file: filename to save the checkerboard image
    """
    # Total squares = inner corners + 1
    total_cols = cols + 1
    total_rows = rows + 1

    # Create an empty image
    img_height = total_rows * square_size_px
    img_width = total_cols * square_size_px
    checkerboard = np.zeros((img_height, img_width), dtype=np.uint8)

    # Fill alternating squares
    for y in range(total_rows):
        for x in range(total_cols):
            if (x + y) % 2 == 0:
                checkerboard[y*square_size_px:(y+1)*square_size_px,
                             x*square_size_px:(x+1)*square_size_px] = 255

    # Save the image
    cv2.imwrite(output_file, checkerboard)
    print(f"Checkerboard saved as {output_file}")

if __name__ == "__main__":
    generate_checkerboard(cols=9, rows=6, square_size_px=50, output_file="checkerboard_9x6.png")