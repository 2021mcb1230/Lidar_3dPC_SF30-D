# Lidar_3dPC_SF30-D
Using SF30-D to genrate 3D-PC(Point Cloud),
# Autonomous Drone Landing System — 1D LiDAR Point Cloud Scanner

Project for a low-cost 3D scanning and obstacle-mapping pipeline using a **LightWare SF30/D 1D LiDAR**, mechanical mirror scanning, CAD/Blender assemblies, and Python acquisition/visualization scripts. kindly Download Apps, Like Blender, and Lightware Studio for using with SF30/D, range of this is upto 250meter

**Author:** Aman Harcharan Singh (`2021MCB1230`)  
**Department:** Mathematics and Computing, IIT Ropar  
**Timeline:** Nov 2024 – May 2025

---

## Repository Structure

```text
├── README.md
├── .gitignore
├── src/
│   ├── Code/
│   │   ├── lwnx_logger.py          # Renamed from Code/alphat.py
│   │   └── lwnx_logger_short.py    # Renamed from Code/Beta.py
│   └── pointcloud/
│       ├── pointcloud_gen_v1.py    # Renamed from Code/PointCloud Genration on 10Nov 2024.py
│       ├── scan_2d_polar.py        # Renamed from Code/Final_2dPC on 26 Nov 2024.py
│       └── live_3d_viewer.py       # Renamed from Code/Final Code on 2Dec2024.py
├── cad/
│   ├── 8face[1].blend
│   ├── laser.blend
│   ├── laser2[1].blend
│   ├── 28BYJ-48 stepper motor.x_t
│   └── STL of Lidar.zip
├── data/
│   ├── sensor_data_log.csv
│   ├── sensor_data_log.txt
│   └── sf30d_point_cloud.ply
└── docs/
    ├── Athavale_2019_IOP_Conf._Ser.__Mater._Sci._Eng._561_012104.pdf
    └── manuals/                    # SF30 Laser Altimeter Manuals (Rev 0–8)
