import serial
import time
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# Configure the serial port
print('Running SF30-D Point Cloud Generator with Dynamic Graph.')
port = serial.Serial('COM9', 115200, timeout=0.000001)  # Update 'COM9' for your system

# Clear any existing data in the buffer
port.readline()

# Parameters
ROTATION_STEP = 1  # Angle increment in degrees per step
FULL_ROTATION = 360.0  # Full rotation in degrees
COLLECTED_POINTS = []  # Store all (x, y) points for visualization
ANGLES = []  # Store corresponding angles

# Initialize Matplotlib figure
fig, ax = plt.subplots(figsize=(8, 8))
scatter = ax.scatter([], [], s=10, c='blue')  # Placeholder for points
ax.set_title("Real-Time 2D Point Cloud from SF30-D LiDAR")
ax.set_xlabel("X (m)")
ax.set_ylabel("Y (m)")
ax.axis('equal')
ax.grid(True)

def read_distance(port):
    """
    Reads a single distance value from the LiDAR.
    """
    try:
        distance_str = port.readline()
        distance = float(distance_str.split(b" ")[0])
        return distance  # Already in meters
    except (ValueError, IndexError):
        return None  # Return None if the data is invalid

def update(frame):
    """
    Updates the graph with new data for each frame.
    """
    global COLLECTED_POINTS, ANGLES

    angle = len(ANGLES) * ROTATION_STEP  # Calculate the current angle
    if angle >= FULL_ROTATION:  # Reset after a full rotation
        COLLECTED_POINTS = []
        ANGLES = []
        # ax.clear()
        ax.set_title("Real-Time 2D Point Cloud from SF30-D LiDAR")
        ax.set_xlabel("X (m)")
        ax.set_ylabel("Y (m)")
        ax.axis('equal')
        ax.grid(True)

    # Read distance from the LiDAR
    distance = read_distance(port)
    if distance is not None and distance > 0:  # Ensure valid distance
        ANGLES.append(np.deg2rad(angle))  # Convert angle to radians
        x = distance * np.cos(np.deg2rad(angle))
        y = distance * np.sin(np.deg2rad(angle))
        COLLECTED_POINTS.append((x, y))
        print(f"Angle: {angle:.1f}°, Distance: {distance:.2f} m")
    else:
        print(f"Angle: {angle:.1f}°, Invalid distance")

    # Update the scatter plot with the new points
    xs, ys = zip(*COLLECTED_POINTS) if COLLECTED_POINTS else ([], [])
    scatter.set_offsets(np.c_[xs, ys])

    # Dynamically adjust the axis limits
    if xs and ys:
        avg_distance = np.mean([np.sqrt(x**2 + y**2) for x, y in COLLECTED_POINTS])
        max_limit = avg_distance * 1.2  # Add a margin of 20%
        ax.set_xlim(-max_limit, max_limit)
        ax.set_ylim(-max_limit, max_limit)

def main():
    try:
        ani = FuncAnimation(fig, update, interval=1)  # Update every 10 ms
        plt.show()
    except KeyboardInterrupt:
        print("Program terminated by user.")
    finally:
        port.close()
        print("LiDAR connection closed.")

if __name__ == "__main__":
    main()
