
# Import time to add a delay between Fibonacci calculations
import time

# Import ROS 2 Python libraries
import rclpy
from rclpy.node import Node

# Import classes used to create and manage an Action Server
from rclpy.action import ActionServer, GoalResponse, CancelResponse

# Import the Fibonacci action interface
from example_interfaces.action import Fibonacci


# Create a ROS 2 node that will act as the Action Server
class FibonacciActionServer(Node):

    # Initialize the node and its Action Server
    def __init__(self):
        # Give the ROS 2 node its name
        super().__init__('fibonacci_action_server')

        # Create an Action Server using the Fibonacci interface
        self._action_server = ActionServer(
            self,                              # Node hosting the server
            Fibonacci,                         # Action interface type
            'fibonacci',                       # Action name
            execute_callback=self.execute_callback,  # Function that executes goals
            goal_callback=self.goal_callback,        # Function that accepts or rejects goals
            cancel_callback=self.cancel_callback     # Function that handles cancellation
        )

        # Print a message when the server is ready
        self.get_logger().info('Fibonacci Action Server is ready')

    # Decide whether an incoming goal should be accepted
    def goal_callback(self, goal_request):

        # Reject goals requesting fewer than one element
        if goal_request.order < 1:
            self.get_logger().info('Goal rejected')
            return GoalResponse.REJECT

        # Log the requested sequence length
        self.get_logger().info(
            f'Goal accepted: order = {goal_request.order}'
        )

        # Accept the incoming goal
        return GoalResponse.ACCEPT

    # Decide whether a cancellation request should be accepted
    def cancel_callback(self, goal_handle):

        # Log that cancellation was requested
        self.get_logger().info('Cancellation requested')

        # Accept the cancellation request
        return CancelResponse.ACCEPT

    # Execute the accepted goal
    def execute_callback(self, goal_handle):

        # Log the beginning of execution
        self.get_logger().info('Executing goal')

        # Read the requested sequence length from the goal
        order = goal_handle.request.order

        # Initialize the Fibonacci sequence
        # For order 1, only zero is needed
        # Otherwise, start with zero and one
        sequence = [0, 1] if order > 1 else [0]

        # Create a feedback message using the Fibonacci interface
        feedback_msg = Fibonacci.Feedback()

        # Continue calculating until the requested length is reached
        while len(sequence) < order:

            # Check whether the client requested cancellation
            if goal_handle.is_cancel_requested:

                # Mark the goal as canceled
                goal_handle.canceled()

                # Create the final result message
                result = Fibonacci.Result()

                # Store the sequence calculated so far
                result.sequence = sequence

                # Log the cancellation
                self.get_logger().info('Goal canceled')

                # Return the result and stop execution
                return result

            # Calculate the next Fibonacci number
            next_number = sequence[-1] + sequence[-2]

            # Add the new number to the sequence
            sequence.append(next_number)

            # Update the feedback message with the current sequence
            feedback_msg.partial_sequence = sequence

            # Publish feedback so the client can receive progress updates
            goal_handle.publish_feedback(feedback_msg)

            # Log the current sequence
            self.get_logger().info(
                f'Feedback: {sequence}'
            )

            # Wait one second before calculating the next number
            time.sleep(1)

        # Mark the goal as successfully completed
        goal_handle.succeed()

        # Create the final result message
        result = Fibonacci.Result()

        # Store the completed Fibonacci sequence
        result.sequence = sequence

        # Log the final sequence
        self.get_logger().info(
            f'Result: {sequence}'
        )

        # Return the final result to the client
        return result


# Main function that starts the ROS 2 node
def main(args=None):

    # Initialize the ROS 2 communication system
    rclpy.init(args=args)

    # Create an instance of the Action Server node
    action_server = FibonacciActionServer()

    # Keep the node running and processing ROS 2 callbacks
    try:
        rclpy.spin(action_server)

    # Execute cleanup when the node is stopped
    finally:
        # Destroy the node and release its resources
        action_server.destroy_node()

        # Shut down the ROS 2 communication system
        rclpy.shutdown()


# Execute main() when this file is run directly
if __name__ == '__main__':
    main()
