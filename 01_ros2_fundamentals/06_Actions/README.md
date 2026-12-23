# ROS 2 Actions

## 1. Introduction

ROS 2 Actions are used to handle **long-running tasks** that require continuous feedback while they are being executed.

Unlike services, which are designed for short request-response interactions, actions allow a client to:

- Send a goal to an action server.
- Receive feedback while the task is running.
- Receive a final result when the task is completed.
- Request cancellation of an ongoing task.

Actions are particularly useful in robotics because many robot operations take time to complete.

**Examples:**
- Moving a robot to a destination.
- Navigating through a map.
- Rotating a robot to a specific angle.
- Picking up an object with a robotic arm.
- Executing a predefined movement.

---

## 2. How Actions Work

ROS 2 Actions use a client-server architecture.

There are two main components:

- **Action Client:** Sends a goal and monitors the execution.
- **Action Server:** Receives goals, executes tasks, publishes feedback, and returns results.

The communication follows this sequence:

1. The client sends a goal to the action server.
2. The server decides whether to accept or reject the goal.
3. If accepted, the server starts executing the task.
4. During execution, the server can send feedback to the client.
5. When execution finishes, the server returns a result.
6. The client can also request cancellation while the task is running.

### Action communication flow

```text
          ACTION CLIENT
                |
                | 1. Send Goal
                v
          ACTION SERVER
                |
                | 2. Accept / Reject
                |
                | 3. Execute Task
                |
                | 4. Publish Feedback
                |-------------------->
                |
                | 5. Return Result
                |-------------------->
                |
                | 6. Handle Cancellation
                <--------------------
```

---

## 3. Goal, Feedback and Result

An action is built around three main elements.

| Element | Description | Example |
|---|---|---|
| Goal | Describes what the client wants the robot to do. | Navigate to position X=5, Y=3. |
| Feedback | Provides updates during execution. | Current position or percentage completed. |
| Result | Contains the final outcome of the task. | Navigation completed successfully. |

### Example: Robot Navigation

Imagine sending a TurtleBot3 to a destination.

**Goal:**
- Target position: X = 5.0, Y = 3.0.

**Feedback:**
- Current position.
- Distance remaining.
- Navigation progress.

**Result:**
- Navigation succeeded.
- Navigation failed.
- Navigation was canceled.

This is a good example of why actions are useful: navigation takes time, and the client may need updates while the robot is moving.

---

## 4. Actions vs. Topics vs. Services

ROS 2 provides different communication mechanisms depending on the requirements.

| Feature | Topics | Services | Actions |
|---|---|---|---|
| Communication | Publish / Subscribe | Request / Response | Goal / Feedback / Result |
| Duration | Continuous | Usually short | Usually long-running |
| Feedback | Continuous messages | No built-in feedback | Built-in feedback |
| Result | No built-in final result | Response | Final result |
| Cancellation | Not built-in | Not built-in | Supported |
| Typical use | Sensor data | Reset a counter | Robot navigation |

### When should you use each?

**Topics**
- When data needs to be continuously published.
- Example: LiDAR measurements, camera images, robot velocity.

**Services**
- When requesting a short operation and waiting for a response.
- Example: Resetting a simulation or requesting a calculation.

**Actions**
- When requesting a task that takes time and requires feedback or cancellation.
- Example: Moving a robot to a destination.

---

## 5. Action Interfaces

Actions use a dedicated interface definition.

An action interface contains three sections:

1. Goal
2. Result
3. Feedback

The sections are separated by `---`.

For example, ROS 2 provides the `Fibonacci` action interface through `example_interfaces`.

Its structure is:

```text
int32 order
---
int32[] sequence
---
int32[] partial_sequence
```

The fields represent:

| Section | Field | Description |
|---|---|---|
| Goal | `order` | Number of Fibonacci elements requested. |
| Result | `sequence` | Final Fibonacci sequence. |
| Feedback | `partial_sequence` | Current sequence during execution. |

This example is useful for learning because it demonstrates how an action can report progress while computing a result.

---

## 6. Action Architecture in ROS 2

An action is not simply a single message exchange.

ROS 2 implements actions using several underlying communication mechanisms, including topics and services.

The action abstraction manages these communications so that developers can work with a single action client and server interface.

You do not normally need to implement these underlying communication mechanisms yourself.

---

## 7. Summary

ROS 2 Actions are designed for long-running operations where the client needs to monitor execution.

Remember:

- **Goal:** What do you want the robot to do?
- **Feedback:** What is happening while the task runs?
- **Result:** What happened when the task finished?
- **Cancellation:** Can the client request that the task stops?

Actions are especially important for mobile robotics, manipulation, and autonomous navigation.

---

## 8. Next Steps

The next lessons will cover:

- [ ] Inspecting action interfaces.
- [ ] Understanding action servers.
- [ ] Implementing a Python action server.
- [ ] Implementing a Python action client.
- [ ] Receiving feedback and results.
- [ ] Canceling an ongoing goal.
- [ ] Using ROS 2 action command-line tools.
- [ ] Integrating actions with TurtleBot3.


---

## 9. Action Interfaces

Before implementing an action server or client, it is important to understand how an action interface is structured.

An action interface defines the information exchanged between the client and server.

It has three sections:

1. **Goal:** The request sent by the client.
2. **Result:** The final response returned by the server.
3. **Feedback:** Progress information sent while the action is executing.

### 9.1 Inspecting an Action Interface

ROS 2 provides the `Fibonacci` action through the `example_interfaces` package.

Its interface contains:

```text
int32 order
---
int32[] sequence
---
int32[] partial_sequence
```

Let's understand each field.

| Section | Field | Data type | Purpose |
|---|---|---|---|
| Goal | `order` | `int32` | Number of Fibonacci elements requested. |
| Result | `sequence` | `int32[]` | Complete Fibonacci sequence returned at the end. |
| Feedback | `partial_sequence` | `int32[]` | Current sequence during execution. |

### 9.2 Understanding the Goal

The client sends the `order` field to the action server.

For example, if the client sends:

```text
order = 5
```

The server is asked to calculate a Fibonacci sequence containing five elements.

### 9.3 Understanding Feedback

While calculating the sequence, the server can send feedback to the client.

For example, the server may send:

```text
[0]
[0, 1]
[0, 1, 1]
[0, 1, 1, 2]
```

These are intermediate updates. They allow the client to monitor the execution before the task is completed.

### 9.4 Understanding the Result

When the calculation finishes, the server returns the final sequence.

For an order of five, the result is:

```text
[0, 1, 1, 2, 3]
```

The result is sent once the action has finished successfully.

### 9.5 Important Concepts

- An action interface is defined using three sections separated by `---`.
- The Goal describes the requested operation.
- Feedback provides intermediate updates.
- The Result contains the final output.
- The client and server must use the same action interface type.

### 9.6 Key Takeaway

Think of an action interface as a contract between the action client and server.

It defines what the client must send, what progress information the server can provide, and what final information the server must return.

---

## 10. Building an Action Server and Client

In this exercise, we will create an Action Server and an Action Client using Python and the `Fibonacci` action interface.

Both nodes will be implemented in the same ROS 2 package but will run as separate executables.

### 10.1 Create the Package

Create an `ament_python` package named `fibonacci_action` with the following dependencies:

- `rclpy`: ROS 2 Python client library.
- `example_interfaces`: Provides the Fibonacci action interface.

Run the following command from your workspace's `src` directory:

```bash
ros2 pkg create --build-type ament_python fibonacci_action --dependencies rclpy example_interfaces
```

### 10.2 Package Structure

The package will contain two Python modules:

- `fibonacci_action_server.py`
- `fibonacci_action_client.py`

The project structure should look like this:

```text
fibonacci_action/
├── package.xml
├── setup.py
├── setup.cfg
├── resource/
│   └── fibonacci_action
└── fibonacci_action/
    ├── __init__.py
    ├── fibonacci_action_server.py
    └── fibonacci_action_client.py
```

### 10.3 Implement the Action Server

The Action Server is responsible for executing the requested operation.

For our Fibonacci example, it will:

1. Receive a goal containing the requested sequence length.
2. Accept or reject the goal.
3. Calculate the Fibonacci sequence.
4. Publish feedback during execution.
5. Return the final sequence.
6. Handle cancellation requests.

Create the file:

`fibonacci_action/fibonacci_action_server.py`

The Python implementation is maintained separately from this README.

### 10.4 Implement the Action Client

The Action Client is responsible for communicating with the Action Server.

It will:

1. Connect to the `/fibonacci` action.
2. Wait until the server is available.
3. Send a goal specifying the requested sequence length.
4. Receive feedback while the server executes the task.
5. Receive and display the final result.

Create the file:

`fibonacci_action/fibonacci_action_client.py`

The Python implementation is maintained separately from this README.

### 10.5 Register the Executables

ROS 2 Python packages use `setup.py` to register executable entry points.

Both nodes must be registered under `console_scripts`.

Create two executable names:

- `fibonacci_server`
- `fibonacci_client`

Each executable must point to the `main()` function of its respective Python module.

This allows us to run both nodes using `ros2 run`.

### 10.6 Build the Package

From the workspace root, build the package:

```bash
colcon build --packages-select fibonacci_action
```

Source the workspace:

```bash
source install/setup.bash
```

After building, ROS 2 should be able to discover the package and its executables.

### 10.7 Run the Action Server

Open the first terminal and source the workspace:

```bash
source install/setup.bash
```

Start the server:

```bash
ros2 run fibonacci_action fibonacci_server
```

Keep this terminal running.

### 10.8 Run the Action Client

Open a second terminal and source the same workspace:

```bash
source install/setup.bash
```

Start the client:

```bash
ros2 run fibonacci_action fibonacci_client
```

The client should connect to the server, send its goal, receive feedback and display the final result.

### 10.9 Verify the Action

ROS 2 provides command-line tools to inspect available actions.

List available actions:

```bash
ros2 action list
```

List actions with their interface types:

```bash
ros2 action list -t
```

Inspect the action server:

```bash
ros2 action info /fibonacci
```

The expected action type is:

`example_interfaces/action/Fibonacci`

### 10.10 Expected Communication Flow

```text
       ACTION CLIENT
             |
             | Send Goal (order)
             v
       ACTION SERVER
             |
             | Accept Goal
             |
             | Calculate Fibonacci
             |
             |---- Feedback -------->
             |---- Feedback -------->
             |---- Feedback -------->
             |
             |---- Final Result ---->
             |
       ACTION CLIENT
```

### 10.11 Key Takeaways

- An Action Server and Action Client are separate ROS 2 nodes.
- Both use the same action interface.
- A single Python package can contain multiple executables.
- `setup.py` registers the executables.
- The server executes the task, while the client requests and monitors it.
- Both nodes can run independently in separate terminals.

### 10.12 Next Steps

- [ ] Implement and test the Python Action Server.
- [ ] Implement and test the Python Action Client.
- [ ] Test goal submission.
- [ ] Observe feedback and final results.
- [ ] Test goal cancellation.
- [ ] Explore ROS 2 CLI action commands.