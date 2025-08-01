import pyfirmata

comport = 'COM3'

board = pyfirmata.Arduino(comport)

# Initialize all LED pins (6 LEDs total)
led_1 = board.get_pin('d:13:o')
led_2 = board.get_pin('d:12:o')
led_3 = board.get_pin('d:11:o')
led_4 = board.get_pin('d:10:o')
led_5 = board.get_pin('d:9:o')
led_6 = board.get_pin('d:8:o')  # Additional LED for eye control

last_finger_count = 0

def led(total, eye_state=None):
    global last_finger_count
    
    # Handle eye state commands first (they take priority)
    if eye_state == "left_closed":
        all_off()
        return
    elif eye_state == "right_open":
        all_on()
        return
    
    # Store the last finger count for reference
    last_finger_count = total
    
    # Control LEDs based on finger count
    if total == 0:
        all_off()
    elif total == 1:
        led_1.write(1)  
        led_2.write(0)
        led_3.write(0)
        led_4.write(0)
        led_5.write(0)
        led_6.write(0)
    elif total == 2:
        led_1.write(0)
        led_2.write(1)
        led_3.write(0)
        led_4.write(0)
        led_5.write(0)
        led_6.write(0)
    elif total == 3:
        led_1.write(0)
        led_2.write(0)
        led_3.write(1)
        led_4.write(0)
        led_5.write(0)
        led_6.write(0)
    elif total == 4:
        led_1.write(0)
        led_2.write(0)
        led_3.write(0)
        led_4.write(1)
        led_5.write(0)
        led_6.write(0)
    elif total == 5:
        led_1.write(0)
        led_2.write(0)
        led_3.write(0)
        led_4.write(0)
        led_5.write(1)
        led_6.write(0)
    elif total == 6:
        all_on()

def all_off():
    """Turn all LEDs off"""
    for led_pin in [led_1, led_2, led_3, led_4, led_5, led_6]:
        led_pin.write(0)

def all_on():
    """Turn all LEDs on"""
    for led_pin in [led_1, led_2, led_3, led_4, led_5, led_6]:
        led_pin.write(1)