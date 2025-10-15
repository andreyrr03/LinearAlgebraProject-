# Image Processing with Linear Algebra

This project is a Python application that demonstrates the use of linear algebra concepts for image processing tasks. It provides a simple graphical user interface (GUI) to apply various transformations to an image and analyze its content.

## Features

- **Image Transformations**: Apply transformations to images, including:
  - **Rotation**: Using 2D rotation matrices.
  - **Scaling**: Using scaling matrices.
  - **Contrast Adjustment**: Through linear intensity transformations.
  - **Grayscale Conversion**: Using a linear combination of color channels.
  - **Binarization**: By applying a threshold.

- **Object Analysis**:
  - **Area Calculation**: Calculates the area of the largest object in an image using Green's Theorem.
  - **Shape Classification**: Identifies the shape of the main object (e.g., circle, square, rectangle).

## Technologies Used

- **Python**
- **OpenCV**: For core image processing functions.
- **NumPy**: For numerical operations and matrix manipulations.
- **Tkinter**: For the graphical user interface.

## How to Run

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/andreyrr03/LinearAlgebraProject-.git
    cd LinearAlgebraProject-
    ```

2.  **Install the dependencies:**
    Make sure you have Python installed. Then, run the following command to install the necessary libraries:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the application:**
    ```bash
    python run_simple.py
    ```
This will launch the GUI, where you can load an image and start applying transformations and analysis.
