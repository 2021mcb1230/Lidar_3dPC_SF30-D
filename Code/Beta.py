#--------------------------------------------------------------------------------------------------------------
# LightWare 2024
#--------------------------------------------------------------------------------------------------------------
import time
import serial
import threading
import queue

# Global variables
counter = 0  # Counts iterations
data_queue = queue.Queue()  # Thread-safe queue for storing data to write
stop_event = threading.Event()  # Signal to stop threads

#--------------------------------------------------------------------------------------------------------------
# LWNX library functions.
#--------------------------------------------------------------------------------------------------------------
# The CRC and packet-handling functions remain unchanged
# ...
_packet_parse_state = 0
_packet_payload_size = 0
_packet_size = 0
_packet_data = []

# Create a CRC-16-CCITT 0x1021 hash of the specified data.
def create_crc(data):
    crc = 0
    for i in data:
        code = crc >> 8
        code ^= int(i)
        code ^= code >> 4
        crc = crc << 8
        crc ^= code
        code = code << 5
        crc ^= code
        code = code << 7
        crc ^= code
        crc &= 0xFFFF
    return crc

# Create raw bytes for a packet.
def build_packet(command, write, data=[]):
    payload_length = 1 + len(data)
    flags = (payload_length << 6) | (write & 0x1)
    packet_bytes = [0xAA, flags & 0xFF, (flags >> 8) & 0xFF, command]
    packet_bytes.extend(data)
    crc = create_crc(packet_bytes)
    packet_bytes.append(crc & 0xFF)
    packet_bytes.append((crc >> 8) & 0xFF)
    return bytearray(packet_bytes)

# Check for packet in byte stream.
def parse_packet(byte):
    global _packet_parse_state, _packet_payload_size, _packet_size, _packet_data
    if _packet_parse_state == 0:
        if byte == 0xAA:
            _packet_parse_state = 1
            _packet_data = [0xAA]
    elif _packet_parse_state == 1:
        _packet_parse_state = 2
        _packet_data.append(byte)
    elif _packet_parse_state == 2:
        _packet_parse_state = 3
        _packet_data.append(byte)
        _packet_payload_size = (_packet_data[1] | (_packet_data[2] << 8)) >> 6
        _packet_payload_size += 2
        _packet_size = 3
        if _packet_payload_size > 1019:
            _packet_parse_state = 0
    elif _packet_parse_state == 3:
        _packet_data.append(byte)
        _packet_size += 1
        _packet_payload_size -= 1
        if _packet_payload_size == 0:
            _packet_parse_state = 0
            crc = _packet_data[_packet_size - 2] | (_packet_data[_packet_size - 1] << 8)
            verify_crc = create_crc(_packet_data[0:-2])
            if crc == verify_crc:
                return True
    return False

# Wait (up to timeout) for a packet of the specified command to be received.
def wait_for_packet(port, command, timeout=0.05):
    global _packet_parse_state, _packet_payload_size, _packet_size, _packet_data
    _packet_parse_state = 0
    _packet_data = []
    _packet_payload_size = 0
    _packet_size = 0
    end_time = time.time() + timeout
    while time.time() < end_time:
        c = port.read(1)
        if len(c) != 0 and parse_packet(ord(c)):
            if _packet_data[3] == command:
                return _packet_data
    return None

# Send a request packet and wait for a response.
def execute_command(port, command, write, data=[], timeout=0.01):
    packet = build_packet(command, write, data)
    for _ in range(4):  # Retry up to 4 times
        port.write(packet)
        response = wait_for_packet(port, command, timeout)
        if response:
            return response
    raise Exception('LWNX command failed to receive a response.')

# Extract a 16-byte string from a string packet.
def get_str16_from_packet(packet):
    return ''.join(chr(packet[i]) for i in range(4, 20) if packet[i] != 0)

def print_product_information(port):
    response = execute_command(port, 0, 0, timeout=0.1)
    print('Product:', get_str16_from_packet(response))
    response = execute_command(port, 2, 0, timeout=0.1)
    print('Firmware: {}.{}.{}'.format(response[6], response[5], response[4]))
    response = execute_command(port, 3, 0, timeout=0.1)
    print('Serial:', get_str16_from_packet(response))

# Parse signal data packet.
def read_full_speed_distance_packet(packetData):
    global counter  # Declare counter as global
    data_point_count = packetData[4]
    counter += 1
    distances = []
    for i in range(data_point_count):
        distance = (packetData[5 + i * 2] | (packetData[6 + i * 2] << 8)) / 100.0
        distances.append(distance)
    print(f'{counter}) Distances: {distances}')

#--------------------------------------------------------------------------------------------------------------
# File-writing thread function
#--------------------------------------------------------------------------------------------------------------
def file_writer(log_file_path):
    with open(log_file_path, 'w') as log_file:
        # Write the header
        log_file.write("Data Point Index,Distances\n")

        while not stop_event.is_set() or not data_queue.empty():
            try:
                # Get data from the queue with a timeout
                data_entry = data_queue.get(timeout=0.1)
                log_file.write(data_entry + "\n")  # Write each data entry on a new line
                data_queue.task_done()  # Mark task as done
            except queue.Empty:
                continue

    print(f"File-writing thread terminated. Data saved in {log_file_path}.")

#--------------------------------------------------------------------------------------------------------------
# Main application.
#--------------------------------------------------------------------------------------------------------------
if __name__ == "__main__":
    print('Running optimized LWNX sample with logging (Multithreaded).')

    # Initialize serial connection
    serial_port_name = 'COM9'
    serial_port_baudrate = 921600
    sensor_port = serial.Serial(serial_port_name, serial_port_baudrate, timeout=0.05)

    # Path to the log file
    log_file_path = 'sensor_data_log.csv'

    # Start the file-writing thread
    writer_thread = threading.Thread(target=file_writer, args=(log_file_path,))
    writer_thread.start()

    try:
        # Print product information
        print_product_information(sensor_port)

        # Configure sensor settings
        execute_command(sensor_port, 77, 1, [8, 0])  # Set return mode to last
        execute_command(sensor_port, 30, 1, [11, 0, 0, 0])  # Set streaming mode

        print('Waiting for incoming data...')

        # Loop to collect and log data
        while counter < 156:  # Stop after 20,000 iterations
            response = wait_for_packet(sensor_port, 40)
            if response:
                data_point_count = response[4]
                distances = [
                    (response[5 + i * 2] | (response[6 + i * 2] << 8)) / 100.0
                    for i in range(data_point_count)
                ]
                
                # Increment counter
                counter += 1

                # Prepare data entry
                data_entry = f"" + ", ".join(map(str, distances))
                data_queue.put(data_entry)  # Add to the queue

                print(f"{counter}) Distances logged: {distances}")
    except KeyboardInterrupt:
        print("Interrupted! Stopping data collection.")
    finally:
        # Signal the file-writing thread to stop
        stop_event.set()
        writer_thread.join()  # Wait for the writer thread to finish

    print("Data collection complete.")
