1. Concept:
   An app that can strip colors from an image, then foreach color it finds, places it in a statistic list (that includes the percentage of the color in the image, the name of the color, and its hex code).
2. Idea:
   Using python and tkinter to create a gui that can display an image, strip colors from it, and display the statistics.
3. Steps:
   - Take an image as input
   - Get the dominant colors of the image using the k-means clustering algorithm
   - Calculate the percentage of each color in the image
   - Display the colors and their statistics in a list
