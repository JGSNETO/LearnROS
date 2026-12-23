
# Import ROS 2 Python libraries
import rclpy
from rclpy.node import Node

# Import the Action Client class
from rclpy.action import ActionClient

# Import the Fibonacci action interface
from example_interfaces.action import Fibonacci


# Create a ROS 2 node that will act as the Action Client
class FibonacciActionClient(Node):

    # Initialize the node and its Action Client
    def __init__(self):
        # Give the ROS 2 node its name
        super().__init__('fibonacci_action_client')

        # Create an Action Client using the Fibonacci interface
        self._action_client = ActionClient(
            self,              # Node hosting the client
            Fibonacci,         # Action interface type
            'fibonacci'        # Action name used by the server
        )

    # Send a goal to the Action Server
    def send_goal(self, order):

        # Log that the client is waiting for the server
        self.get_logger().info('Waiting for Action Server...')

        # Wait until the Action Server becomes available
        self._action_client.wait_for_server()

        # Create a goal message using the Fibonacci interface
        goal_msg = Fibonacci.Goal()

        # Set the requested number of Fibonacci elements
        goal_msg.order = order

        # Log the goal being sent
        self.get_logger().info(
            f'Sending goal: order = {order}'
        )

        # Send the goal asynchronously
        # Register feedback_callback to receive progress updates
        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )

        # Register a callback to process the server's goal response
        self._send_goal_future.add_done_callback(
            self.goal_response_callback
        )

    # Process the server's response to the submitted goal
    def goal_response_callback(self, future):

        # Retrieve the goal handle from the completed Future
        goal_handle = future.result()

        # Check whether the server accepted the goal
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            return

        # Log that the server accepted the goal
        self.get_logger().info('Goal accepted')

        # Request the final result asynchronously
        self._get_result_future = goal_handle.get_result_async()

        # Register a callback to process the final result
        self._get_result_future.add_done_callback(
            self.result_callback
        )

    # Receive feedback messages while the server executes the goal
    def feedback_callback(self, feedback_msg):

        # Extract the feedback from the received message
        feedback = feedback_msg.feedback

        # Display the current Fibonacci sequence
        self.get_logger().info(
            f'Received feedback: {feedback.partial_sequence}'
        )

    # Process the final result returned by the server
    def result_callback(self, future):

        # Retrieve the result from the completed Future
        result = future.result().result

        # Display the final Fibonacci sequence
        self.get_logger().info(
            f'Final result: {result.sequence}'
        )

        # Shut down ROS 2 after receiving the result
        rclpy.shutdown()


# Main function that starts the ROS 2 node
def main(args=None):

    # Initialize the ROS 2 communication system
    rclpy.init(args=args)

    # Create an instance of the Action Client node
    action_client = FibonacciActionClient()

    # Send a goal requesting five Fibonacci elements
    action_client.send_goal(5)

    # Keep the node running to process responses and feedback
    rclpy.spin(action_client)


# Execute main() when this file is run directly
if __name__ == '__main__':
    main()
