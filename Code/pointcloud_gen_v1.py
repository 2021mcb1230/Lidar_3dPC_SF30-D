import serial
import time
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Serial port configuration
port = serial.Serial('COM9', 115200, timeout=0.01)
port.readline()  # Clear initial buffer

# Parameters for the 3D point cloud simulation
data_points = []  # To store (x, y, z) points
num_horizontal_angles = 36  # Example: 36 angles in horizontal plane
num_vertical_angles = 10    # Example: 10 angles in vertical plane

try:
    print("Collecting 3D data...")

    # Loop through vertical angles
    for v_angle in np.linspace(-15, 15, num_vertical_angles):  # Vertical range (-15 to 15 degrees)
        for h_angle in np.linspace(0, 360, num_horizontal_angles):  # Horizontal range (0 to 360 degrees)
            # Read the distance value
            distance_str = port.readline()

            try:
                # Parse the distance value
                distance = float(distance_str.split(b" ")[0])
            except (ValueError, IndexError):
                distance = -1.0  # Invalid reading, ignore

            if distance > 0:
                # Convert angles to radians
                v_angle_rad = np.radians(v_angle)
                h_angle_rad = np.radians(h_angle)

                # Calculate (x, y, z) coordinates
                x = distance * np.cos(v_angle_rad) * np.cos(h_angle_rad)
                y = distance * np.cos(v_angle_rad) * np.sin(h_angle_rad)
                z = distance * np.sin(v_angle_rad)

                # Append the (x, y, z) point to data_points
                data_points.append((x, y, z))

                # Print log entry
                print(f"Point: ({x:.2f}, {y:.2f}, {z:.2f}) at distance {distance:.2f} m")

            time.sleep(0.05)  # Delay for stable readings

except KeyboardInterrupt:
    print("Data collection stopped by user.")
finally:
    port.close()
    print("Serial port closed.")

# Separate x, y, and z coordinates for plotting
x_points, y_points, z_points = zip(*data_points)

# Plotting the 3D point cloud
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')
ax.scatter(x_points, y_points, z_points, s=10, c='blue', marker='o')

# Setting labels
ax.set_xlabel("X (m)")
ax.set_ylabel("Y (m)")
ax.set_zlabel("Z (m)")
ax.set_title("3D Point Cloud from SF30-D LiDAR")
plt.show()
