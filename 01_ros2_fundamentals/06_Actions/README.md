# ROS 2 Actions

> **Distribution:** Humble · **Language:** Python · **Library:** `rclpy`

## Contents

1. [Introduction](#1-introduction)
2. [How actions work](#2-how-actions-work)
3. [Actions vs. topics vs. services](#3-actions-vs-topics-vs-services)
4. [Action interfaces](#4-action-interfaces)
5. [Exercise: Fibonacci server and client](#5-exercise-fibonacci-server-and-client)
6. [The `rclpy.action` API](#6-the-rclpyaction-api)
7. [`ServerGoalHandle` reference](#7-servergoalhandle-reference)
8. [Summary and next steps](#8-summary-and-next-steps)

---

## 1. Introduction

Actions handle **long-running tasks** that may need progress updates or cancellation. An action client can:

- send a goal to an action server,
- receive feedback while the task runs,
- receive a final result, and
- request cancellation.

Typical robotics uses include navigating to a destination, rotating to a given angle, picking up an object with an arm and executing a predefined movement.

---

## 2. How actions work

- **Action client:** sends a goal and monitors its execution.
- **Action server:** accepts or rejects goals, executes them, publishes feedback and returns results.

```text
ACTION CLIENT                         ACTION SERVER
      |                                     |
      |----------- Send goal -------------->|
      |<---------- Accept / reject ---------|
      |                                     |  execute task
      |<---------- Feedback (repeated) -----|
      |- - - - - - Cancel request - - - - ->|  (optional)
      |<- - - - - - Cancel response - - - - |
      |----------- Request result --------->|
      |<---------- Result ------------------|
```

The client libraries provide the result request through their API. Under the hood, an action is built from services (goal, cancel, result) and topics (feedback, status). You do not normally implement these yourself.

### Goal, feedback and result

| Element | Purpose | Navigation example |
|---|---|---|
| Goal | What the client wants done | Drive to X = 5.0, Y = 3.0 |
| Feedback | Progress during execution | Current position, distance remaining |
| Result | Final outcome data | Data returned when navigation ends |

A goal also ends with a **status** (succeeded, canceled or aborted), which is separate from the result message.

---

## 3. Actions vs. topics vs. services

| Feature | Topics | Services | Actions |
|---|---|---|---|
| Pattern | Publish / subscribe | Request / response | Goal / feedback / result |
| Duration | Continuous | Short | Long-running |
| Feedback | Not applicable | None | Built in |
| Final result | None | Response | Result |
| Cancellation | Not built in | Not built in | Supported |
| Typical use | LiDAR, camera, velocity | Reset a simulation, quick calculation | Robot navigation |

---

## 4. Action interfaces

An action interface is the contract between client and server. It has three sections separated by `---`, in this order: **goal, result, feedback**. Both sides must use the same interface type.

This guide uses `example_interfaces/action/Fibonacci`:

```text
# Goal
int32 order
---
# Result
int32[] sequence
---
# Feedback
int32[] sequence
```

> **Watch out:** `action_tutorials_interfaces/action/Fibonacci`, used in some tutorials, names the feedback field `partial_sequence`. In `example_interfaces` it is `sequence`.

Inspect it yourself:

```bash
ros2 interface show example_interfaces/action/Fibonacci
```

In this exercise, `order` is the number of elements requested. For `order = 5`:

```text
Feedback: [0, 1, 1]
Feedback: [0, 1, 1, 2]
Feedback: [0, 1, 1, 2, 3]
Result:   [0, 1, 1, 2, 3]
```

The meaning of `order` is set by the server code, not the interface. The official ROS 2 example server returns `order + 1` elements.

---

## 5. Exercise: Fibonacci server and client

The server and client are separate nodes, built as two executables in one package.

### 5.1 Create the package

From your workspace's `src` directory:

```bash
ros2 pkg create --build-type ament_python fibonacci_action \
  --dependencies rclpy example_interfaces
```

### 5.2 Package structure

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

The Python implementations are maintained separately from this README.

### 5.3 Server responsibilities (`fibonacci_action_server.py`)

1. Create an action server named `fibonacci`.
2. Accept or reject each goal.
3. Calculate the sequence, publishing feedback along the way.
4. Accept and handle cancellation requests.
5. Set the final status and return the result.

### 5.4 Client responsibilities (`fibonacci_action_client.py`)

1. Create an action client for `fibonacci`.
2. Wait for the server.
3. Send a goal with the requested `order`.
4. Check whether the goal was accepted.
5. Receive feedback, then request and display the result.

### 5.5 Register the executables

In `setup.py`:

```python
entry_points={
    'console_scripts': [
        'fibonacci_server = fibonacci_action.fibonacci_action_server:main',
        'fibonacci_client = fibonacci_action.fibonacci_action_client:main',
    ],
},
```

### 5.6 Build

From the workspace root:

```bash
source /opt/ros/humble/setup.bash
colcon build --packages-select fibonacci_action
```

### 5.7 Run

Terminal 1:

```bash
source install/setup.bash
ros2 run fibonacci_action fibonacci_server
```

Terminal 2:

```bash
source install/setup.bash
ros2 run fibonacci_action fibonacci_client
```

### 5.8 Verify from the command line

While the server is running:

```bash
ros2 action list
ros2 action list -t
ros2 action info /fibonacci -t
ros2 action send_goal /fibonacci example_interfaces/action/Fibonacci "{order: 5}" --feedback
```

The expected type is `example_interfaces/action/Fibonacci`.

---

## 6. The `rclpy.action` API

| Component | Purpose |
|---|---|
| `ActionServer` | Creates and manages an action server |
| `ActionClient` | Sends goals and receives feedback and results |
| `ServerGoalHandle` | Represents one accepted goal on the server |
| `GoalResponse` | `ACCEPT` or `REJECT` an incoming goal |
| `CancelResponse` | `ACCEPT` or `REJECT` a cancellation request |

### Enabling cancellation

**By default, `ActionServer` accepts every goal and rejects every cancellation request.** To support cancellation:

- Provide a `cancel_callback` that returns `CancelResponse.ACCEPT`.
- Let the node process the request while a goal is running: use a `ReentrantCallbackGroup` with a `MultiThreadedExecutor`.

```python
# Inside the node's __init__
self._action_server = ActionServer(
    self,
    Fibonacci,
    'fibonacci',
    execute_callback=self.execute_callback,
    cancel_callback=lambda goal_handle: CancelResponse.ACCEPT,
    callback_group=ReentrantCallbackGroup(),
)
```

```python
# Inside main()
rclpy.spin(node, executor=MultiThreadedExecutor())
```

---

## 7. `ServerGoalHandle` reference

ROS 2 creates one `ServerGoalHandle` for each accepted goal and passes it to your execution callback. You never instantiate it yourself. In `execute_callback(self, goal_handle)`, `goal_handle` is the object and `goal_handle.request` is the goal message.

### 7.1 Properties (no parentheses)

| Property | Returns |
|---|---|
| `request` | The goal message, e.g. `goal_handle.request.order` |
| `goal_id` | The goal's UUID |
| `is_active` | `True` until the goal reaches a final state |
| `is_cancel_requested` | `True` while the status is `STATUS_CANCELING` |
| `status` | A `GoalStatus` value |

Status values, from `action_msgs.msg.GoalStatus`:

| Constant | Value |
|---|---:|
| `STATUS_UNKNOWN` | 0 |
| `STATUS_ACCEPTED` | 1 |
| `STATUS_EXECUTING` | 2 |
| `STATUS_CANCELING` | 3 |
| `STATUS_SUCCEEDED` | 4 |
| `STATUS_CANCELED` | 5 |
| `STATUS_ABORTED` | 6 |

### 7.2 Methods

| Method | Purpose |
|---|---|
| `publish_feedback(msg)` | Sends an action `Feedback` message |
| `succeed()` | Marks the goal succeeded |
| `abort()` | Marks the goal aborted after a failure |
| `canceled()` | Marks the goal canceled. Use only after a cancel request is accepted |
| `execute()` | Schedules the execution callback. The default accepted-goal handler calls it for you |
| `destroy()` | Releases the underlying handle. Normally managed by the server |

Call `succeed()`, `abort()` or `canceled()` before returning from the execution callback, and always return a `Result` object. If no final state is set, the goal is aborted.

`==` and `!=` compare goal handles by `goal_id`.

### 7.3 Example execution callback

```python
import time
from example_interfaces.action import Fibonacci


def execute_callback(self, goal_handle):
    order = goal_handle.request.order
    sequence = [0, 1][:max(order, 0)]

    while len(sequence) < order:
        if goal_handle.is_cancel_requested:
            goal_handle.canceled()
            return Fibonacci.Result(sequence=sequence)

        sequence.append(sequence[-1] + sequence[-2])
        goal_handle.publish_feedback(Fibonacci.Feedback(sequence=sequence))
        time.sleep(1)  # Slows execution so you can observe it

    goal_handle.succeed()
    return Fibonacci.Result(sequence=sequence)
```

`sequence` is an `int32[]`, so large values of `order` will overflow it. Reject them in a `goal_callback`.

### 7.4 Private attributes

Names starting with an underscore (`_goal_handle`, `_action_server`, `_goal_info`, `_goal_request`) are implementation details and may change between versions. Use the public API, such as `goal_handle.request`.

### 7.5 Inspect the source yourself

```python
import inspect
from rclpy.action.server import ServerGoalHandle

print(inspect.getfile(ServerGoalHandle))    # source file location
print(inspect.getsource(ServerGoalHandle))  # whole class
print(inspect.getsource(ServerGoalHandle.publish_feedback))
print(dir(ServerGoalHandle))                # available attributes
help(ServerGoalHandle)                      # documentation
```

- [Action server implementation (Humble)](https://github.com/ros2/rclpy/blob/humble/rclpy/rclpy/action/server.py)
- [ROS 2 Humble documentation](https://docs.ros.org/en/humble/)

The source of your installed version is the authoritative reference for its behavior.

---

## 8. Summary and next steps

- **Goal:** what should be done?
- **Feedback:** what is happening now?
- **Result:** what came out of it?
- **Status:** did it succeed, abort or get canceled?

### Checklist

- [ ] Inspect the action interface.
- [ ] Implement the Python action server.
- [ ] Implement the Python action client.
- [ ] Test goal submission, feedback and results.
- [ ] Test goal cancellation.
- [ ] Explore the `ros2 action` commands.
- [ ] Integrate actions with TurtleBot3.

### Going deeper

- How does `ActionServer` receive a goal request?
- How does it invoke `goal_callback`?
- How does it create a `ServerGoalHandle`?
- How does it invoke `execute_callback`?