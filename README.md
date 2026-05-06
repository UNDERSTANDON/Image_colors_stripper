# Image Color Stripper

A personal Python application that extracts and analyzes all unique colors from an image.

## Features

- Upload an image (PNG, JPG, JPEG, BMP, GIF)
- Extracts all unique colors using pixel analysis
- Calculates the percentage of each color in the image
- Displays colors with hex codes and color names (for top 5 colors)
- GUI built with Tkinter

## Requirements

- Python 3.x
- Dependencies listed in requirements.txt:
  - Pillow
  - numpy
  - webcolors
  - scipy

## Installation

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```
python main.py
```

1. Click "Upload Image" to select an image file
2. The app will process the image and display all unique colors in the list
3. Each row shows the hex code, percentage, and color name (for top 5)

## Notes

This is a personal project for analyzing image color palettes. It may take time to process large images with many unique colors.