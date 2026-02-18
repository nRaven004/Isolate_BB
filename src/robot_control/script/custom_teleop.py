#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist
import sys
import select
import termios
import tty
import os
import threading

# ---------- Key bindings ----------
move_bindings = {
    'w': (1, 0, 0, 0),    # forward
    's': (-1, 0, 0, 0),   # backward
    'a': (0, 0, 0, 1),    # turn left
    'd': (0, 0, 0, -1),   # turn right
    'q': (0, 0, 0, 0),    # stop
}

speed_bindings = {
    'z': (0.9, 0.9),     # slower
    'c': (1.1, 1.1),     # faster
}

def get_key():
    tty.setraw(sys.stdin.fileno())
    select.select([sys.stdin], [], [], 0)
    key = sys.stdin.read(1)
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key

# ---------- Main ----------
if __name__ == '__main__':
    settings = termios.tcgetattr(sys.stdin)

    rospy.init_node('keyboard_teleop')
    pub = rospy.Publisher('/cmd_vel_mux/input/teleop', Twist, queue_size=10)

    linear_speed = 3.0
    angular_speed = 2.0

    try:
        print("🕹️ Teleop Control for Two-Wheel Robot")
        print("Move: w (forward), s (backward)")
        print("Turn: a (left), d (right)")
        print("Stop: q")
        print("Speed: z (slower), c (faster)")
        print("Press CTRL+C to quit\n")

        while not rospy.is_shutdown():
            key = get_key()

            # ---- movement ----
            if key in move_bindings:
                x, y, z, th = move_bindings[key]
            elif key in speed_bindings:
                linear_speed *= speed_bindings[key][0]
                angular_speed *= speed_bindings[key][1]
                print(f"⚡ Speed updated: linear={linear_speed:.2f}, angular={angular_speed:.2f}")
                continue
            elif key == '\x03':  # CTRL+C
                break
            else:
                x = y = z = th = 0

            twist = Twist()
            twist.linear.x = x * linear_speed
            twist.angular.z = th * angular_speed
            pub.publish(twist)

    except Exception as e:
        print(f"❗ Error: {e}")

    finally:
        pub.publish(Twist())  # stop robot
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)

