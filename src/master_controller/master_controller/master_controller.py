import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String
from mocap_msgs.msg import RigidBodies


class MasterControlNode(Node):
    def __init__(self):
        super().__init__('master_control_node')

        # Initial FSM state
        self.current_state = 'Idle'

        # Flags
        self.signal_state = False
        self.pose_received = False
        self.boarding_triggered = False  # Set to True when "First Student" is received

        # Publisher
        self.vehicle_state_pub = self.create_publisher(String, '/vehicle_state', 10)

        # Subscribers
        self.create_subscription(Bool, '/signal_state', self.signal_state_callback, 10)
        self.create_subscription(RigidBodies, '/pose_modelcars', self.pose_callback, 10)
        self.create_subscription(String, '/student_location', self.student_location_callback, 10)

        # Timer
        self.timer = self.create_timer(0.2, self.evaluate_conditions)

        self.get_logger().info('Master Control Node Initialized. Waiting for /pose_modelcars...')

    def signal_state_callback(self, msg):
        self.signal_state = msg.data
        self.get_logger().info(f'Received signal_state (green=True/red=False): {self.signal_state}')

    def pose_callback(self, msg):
        if not self.pose_received:
            self.pose_received = True
            self.get_logger().info('Received /pose_modelcars.')

    def student_location_callback(self, msg):
        if msg.data == "First Student" and not self.boarding_triggered:
            self.boarding_triggered = True
            self.get_logger().info('Student detected: "First Student" — triggering Boarding state.')

    def evaluate_conditions(self):
        if not self.pose_received:
            self.get_logger().debug('Waiting for pose before evaluating conditions...')
            return

        # Control loop logic — prioritize Boarding > Driving > Idle
        if self.boarding_triggered:
            self.set_state('Boarding')
        elif self.signal_state:
            self.set_state('Driving')
        else:
            self.set_state('Idle')

        # Publish current state
        msg = String()
        msg.data = self.current_state
        self.vehicle_state_pub.publish(msg)
        self.get_logger().info(f'Published vehicle_state: {msg.data}')

    def set_state(self, new_state):
        if self.current_state != new_state:
            self.get_logger().info(f'Transitioning from {self.current_state} to {new_state}')
            self.current_state = new_state


def main(args=None):
    rclpy.init(args=args)
    node = MasterControlNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Node shutdown requested by user.')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

