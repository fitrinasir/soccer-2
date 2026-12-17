GROUP = 1

# Motor channels on MOTION:BIT
LEFT_MOTOR = MotionBitMotorChannel.M1
RIGHT_MOTOR = MotionBitMotorChannel.M2
LEFT_INVERT = False    # True if left wheel spins the wrong way
RIGHT_INVERT = False   # True if right wheel spins the wrong way

MAX_INPUT = 255        # biggest value the joystick sends
DEADZONE = 20          # inputs below this = stop
MIN_POWER = 80         # lowest power that still turns the motor
MAX_POWER = 255        # full power
TIMEOUT_MS = 400       # stop if radio signal is lost

left_cmd = 0
right_cmd = 0
last_rx = 0

def to_power(cmd):
    a = abs(cmd)
    if a < DEADZONE:
        return 0
    a = min(a, MAX_INPUT)
    return MIN_POWER + (a - DEADZONE) * (MAX_POWER - MIN_POWER) / (MAX_INPUT - DEADZONE)

def run(channel, cmd, invert):
    p = Math.round(to_power(cmd))
    if p == 0:
        motionbit.brake_motor(channel)
        return
    fwd = cmd > 0
    if invert:
        fwd = not fwd
    if fwd:
        motionbit.run_motor(channel, MotionBitMotorDirection.FORWARD, p)
    else:
        motionbit.run_motor(channel, MotionBitMotorDirection.REVERSE, p)

def drive(l, r):
    run(LEFT_MOTOR, l, LEFT_INVERT)
    run(RIGHT_MOTOR, r, RIGHT_INVERT)

def forward(s=200):
    drive(s, s)

def reverse(s=200):
    drive(-s, -s)

def left(s=200):
    drive(-s, s)

def right(s=200):
    drive(s, -s)

def stop():
    motionbit.brake_motor(LEFT_MOTOR)
    motionbit.brake_motor(RIGHT_MOTOR)

def on_received_value(name, value):
    global left_cmd, right_cmd, last_rx
    if name == "L":
        left_cmd = value
    elif name == "R":
        right_cmd = value
    last_rx = input.running_time()
radio.on_received_value(on_received_value)

radio.set_group(GROUP)
last_rx = input.running_time()
basic.show_number(GROUP)

def on_forever():
    if input.running_time() - last_rx > TIMEOUT_MS:
        stop()
    else:
        drive(left_cmd, right_cmd)
    basic.pause(20)
basic.forever(on_forever)
