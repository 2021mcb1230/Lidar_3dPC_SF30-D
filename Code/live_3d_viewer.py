import serial
import time
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D

# Configure the serial port
print('Running SF30-D Point Cloud Generator with Dynamic 3D Graph.')
port = serial.Serial('COM9', 115200, timeout=0.000001)  # Update 'COM9' for your system

# Clear any existing data in the buffer
port.readline()

# Parameters
ROTATION_STEP = 1  # Angle increment in degrees per step
FULL_ROTATION = 360.0  # Full rotation in degrees
COLLECTED_POINTS = []  # Store all (x, y, z) points for visualization
ANGLES = []  # Store corresponding angles
Z_HEIGHT = 0  # Assumed height, can be modified if you have Z data

# Initialize Matplotlib figure for 3D plot
fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection='3d')
scatter = ax.scatter([], [], [], s=10, c='blue')  # Placeholder for points
ax.set_title("Real-Time 3D Point Cloud from SF30-D LiDAR")
ax.set_xlabel("X (m)")
ax.set_ylabel("Y (m)")
ax.set_zlabel("Z (m)")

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
        ax.set_title("Real-Time 3D Point Cloud from SF30-D LiDAR")
        ax.set_xlabel("X (m)")
        ax.set_ylabel("Y (m)")
        ax.set_zlabel("Z (m)")

    # Read distance from the LiDAR
    distance = read_distance(port)
    if distance is not None and distance > 0:  # Ensure valid distance
        ANGLES.append(np.deg2rad(angle))  # Convert angle to radians
        x = distance * np.cos(np.deg2rad(angle))
        y = distance * np.sin(np.deg2rad(angle))
        z = Z_HEIGHT  # Here, we assume constant Z height for simplicity
        COLLECTED_POINTS.append((x, y, z))
        print(f"Angle: {angle:.1f}°, Distance: {distance:.2f} m, Z: {z} m")
    else:
        print(f"Angle: {angle:.1f}°, Invalid distance")

    # Update the scatter plot with the new points
    xs, ys, zs = zip(*COLLECTED_POINTS) if COLLECTED_POINTS else ([], [], [])
    scatter._offsets3d = (xs, ys, zs)

    # Dynamically adjust the axis limits
    if xs and ys:
        avg_distance = np.mean([np.sqrt(x**2 + y**2 + z**2) for x, y, z in COLLECTED_POINTS])
        max_limit = avg_distance * 1.2  # Add a margin of 20%
        ax.set_xlim(-max_limit, max_limit)
        ax.set_ylim(-max_limit, max_limit)
        ax.set_zlim(-max_limit, max_limit)

def save_graph():
    """
    Saves the current 3D graph to a file.
    """
    file_path = "total_movement_graph.png"
    plt.savefig(file_path)
    print(f"Graph saved as {file_path}")

def main():
    try:
        ani = FuncAnimation(fig, update, interval=1)  # Update every 1 ms
        plt.show()
    except KeyboardInterrupt:
        print("Program terminated by user.")
        save_graph()  # Save the graph on termination
    finally:
        port.close()
        print("LiDAR connection closed.")

if __name__ == "__main__":
    main()
