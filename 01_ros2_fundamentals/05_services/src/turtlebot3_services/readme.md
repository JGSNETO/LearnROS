## Running the Service Server

Open a terminal and navigate to the ROS 2 services package:

```bash
cd /home/jgsnto/LearnROS/01_ros2_fundamentals/05_services
```

Source ROS 2 Humble and build the package:

```bash
source /opt/ros/humble/setup.bash
colcon build --packages-select turtlebot3_services --symlink-install
```

Source the workspace and start the service server:

```bash
source install/setup.bash
ros2 run turtlebot3_services reset_server
```

The server will now be running and waiting for service requests.

## Calling the Service

Open a **second terminal** and source the ROS 2 environment and workspace:

```bash
source /opt/ros/humble/setup.bash
cd /home/jgsnto/LearnROS/01_ros2_fundamentals/05_services
source install/setup.bash
```

You can enable or disable the robot's motion using the `toggle_robot_motion` service.

**Enable robot motion:**

```bash
ros2 service call /toggle_robot_motion example_interfaces/srv/SetBool "{data: true}"
```

**Disable robot motion:**

```bash
ros2 service call /toggle_robot_motion example_interfaces/srv/SetBool "{data: false}"
```

## Using the Custom Client

Instead of calling the service manually, you can use the client executable included in the `turtlebot3_services` package.

**Enable robot motion:**

```bash
ros2 run turtlebot3_services reset_client true
```

**Disable robot motion:**

```bash
ros2 run turtlebot3_services reset_client false
```

The client sends a request to the server using the `SetBool` service interface.

## Expected Workflow

1. Build the `turtlebot3_services` package.
2. Start the `reset_server` in the first terminal.
3. Source the workspace in a second terminal.
4. Send requests using either the ROS 2 CLI or the custom client.
5. The server processes the request and returns a response indicating whether the operation was successful.