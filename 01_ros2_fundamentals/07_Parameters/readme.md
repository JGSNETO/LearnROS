# 07 – ROS 2 Parameters

## 1. Introduction

ROS 2 parameters allow developers to configure nodes without modifying their source code.

A parameter is a named configuration value associated with a ROS 2 node. It can control settings such as:

- Publishing frequency
- Robot speed limits
- Sensor configuration
- Control gains
- Navigation settings
- Simulation parameters

Parameters can be declared, read, modified, and inspected at runtime using Python APIs or ROS 2 command-line tools.

This section covers how to work with parameters using `rclpy`.

---
  
## 2. What Are ROS 2 Parameters?

A ROS 2 parameter is a configuration value managed by an individual node.

For example, a node responsible for publishing robot speed could have the following parameters:

| Parameter | Example value | Purpose |
|---|---:|---|
| `publish_rate` | `2.0` | Publishing frequency in Hz |
| `max_speed` | `1.5` | Maximum linear speed |
| `enabled` | `true` | Enable or disable functionality |
| `robot_name` | `"turtlebot3"` | Robot identifier |

Parameters allow us to change the behavior of a node without changing its source code.

### 2.1 Parameters Belong to Individual Nodes

Each node manages its own parameters.

Two different nodes can have parameters with the same name but different values.

For example:

```text
speed_publisher
    └── publish_rate = 2.0

sensor_publisher
    └── publish_rate = 10.0
```

These are independent parameters because they belong to different nodes.

### 2.2 Parameters vs. Topics, Services and Actions

| ROS 2 mechanism | Main purpose |
|---|---|
| Topics | Continuous data communication |
| Services | Request and response communication |
| Actions | Long-running tasks with feedback and results |
| Parameters | Node configuration |

Parameters configure how a node behaves. They are not intended to replace topics, services, or actions.

---

## 3. Understanding ROS 2 Parameters

### 3.1 Where Do Parameters Come From?

The ROS 2 Python client library provides parameter functionality through the `rclpy.node.Node` class.

Some important methods include:

| Method | Purpose |
|---|---|
| `declare_parameter()` | Declares a parameter |
| `get_parameter()` | Retrieves a parameter |
| `get_parameters()` | Retrieves multiple parameters |
| `set_parameters()` | Updates parameters |
| `set_parameters_atomically()` | Attempts to update multiple parameters as one operation |
| `describe_parameter()` | Retrieves parameter metadata |
| `list_parameters()` | Lists declared parameters |

These methods are provided by ROS 2. The developer decides which parameters to declare and how the node uses them.

### 3.2 How Parameters Work

The typical parameter workflow is:

1. A node declares a parameter.
2. The parameter receives a default value or an override.
3. The node retrieves the parameter value.
4. The node uses the value in its functionality.
5. The parameter can be changed at runtime if the node allows it.

### 3.3 Parameters and Hardcoded Values

Consider a publishing frequency.

Without parameters, the frequency could be hardcoded:

```python
timer = self.create_timer(0.5, self.timer_callback)
```

The publishing interval is fixed at 0.5 seconds.

With a parameter, the interval can be configured:

```python
self.declare_parameter('publish_rate', 2.0)

publish_rate = self.get_parameter('publish_rate').value

timer_period = 1.0 / publish_rate

timer = self.create_timer(timer_period, self.timer_callback)
```

The node now uses a configurable publishing frequency.

**Important:** Changing the parameter later does not automatically recreate the timer. The application must implement the logic to respond to parameter changes.

---

## 4. Declaring Parameters

Before a node can use a parameter, it normally needs to declare it.

The `declare_parameter()` method is provided by the ROS 2 `Node` class.

### 4.1 Declaring a Parameter

The basic syntax is:

```python
self.declare_parameter('parameter_name', default_value)
```

Example:

```python
self.declare_parameter('max_speed', 1.5)
```

This declares a parameter called `max_speed` with a default value of `1.5`.

### 4.2 Declaring Multiple Parameters

A node can declare several parameters:

```python
self.declare_parameter('max_speed', 1.5)
self.declare_parameter('min_speed', 0.1)
self.declare_parameter('enabled', True)
```

Each parameter is declared independently.

### 4.3 Declaring a Parameter Without a Default Value

A parameter can also be declared without explicitly providing a default value:

```python
self.declare_parameter('robot_name')
```

In this case, the parameter has no default value unless an override or another declaration mechanism supplies one. Its type may remain unset until a value is provided, depending on the declaration options.

### 4.4 Parameter Descriptors

ROS 2 supports parameter descriptors through `rcl_interfaces.msg.ParameterDescriptor`.

A descriptor allows the developer to provide metadata such as:

- Description
- Read-only status
- Integer ranges
- Floating-point ranges

Example:

```python
from rcl_interfaces.msg import ParameterDescriptor

descriptor = ParameterDescriptor()
descriptor.description = 'Maximum allowed robot speed'
descriptor.read_only = False

self.declare_parameter(
    'max_speed',
    1.5,
    descriptor
)
```

Descriptors describe a parameter. They do not automatically implement application-specific behavior.

---

## 5. Reading Parameters

After declaring a parameter, the node can retrieve its value.

### 5.1 Using `get_parameter()`

The `get_parameter()` method retrieves a parameter object.

```python
parameter = self.get_parameter('max_speed')
```

The parameter value can be accessed using `.value`:

```python
max_speed = self.get_parameter('max_speed').value
```

### 5.2 Understanding the Returned Object

`get_parameter()` returns a ROS 2 `Parameter` object.

The object contains information such as:

| Attribute | Purpose |
|---|---|
| `name` | Parameter name |
| `type_` | Parameter data type |
| `value` | Parameter value |

Example:

```python
parameter = self.get_parameter('max_speed')

self.get_logger().info(f'Name: {parameter.name}')
self.get_logger().info(f'Type: {parameter.type_}')
self.get_logger().info(f'Value: {parameter.value}')
```

### 5.3 Reading Multiple Parameters

Use `get_parameters()` to retrieve multiple parameters:

```python
parameters = self.get_parameters([
    'max_speed',
    'min_speed',
    'enabled'
])
```

The method returns a list of parameter objects.

You can access each value individually:

```python
max_speed = parameters[0].value
min_speed = parameters[1].value
enabled = parameters[2].value
```

---

## 6. Setting Parameters

ROS 2 allows parameters to be modified after a node has started.

This makes it possible to adjust node configuration without restarting the application.

### 6.1 Setting a Parameter Inside a Node

Use `set_parameters()` to update a parameter:

```python
from rclpy.parameter import Parameter

self.set_parameters([
    Parameter('max_speed', value=2.0)
])
```

The method returns parameter results indicating whether the updates were accepted.

### 6.2 Setting Multiple Parameters

Multiple parameters can be updated in one call:

```python
self.set_parameters([
    Parameter('max_speed', value=2.0),
    Parameter('min_speed', value=0.2)
])
```

Each parameter update is evaluated by the node.

### 6.3 Setting Parameters Atomically

Use `set_parameters_atomically()` when multiple updates should be accepted or rejected together.

```python
result = self.set_parameters_atomically([
    Parameter('max_speed', value=2.0),
    Parameter('min_speed', value=0.2)
])

if result.successful:
    self.get_logger().info('Parameters updated successfully')
else:
    self.get_logger().error(result.reason)
```

Atomic updates prevent a partial update of the requested parameter set when validation rejects the operation.

### 6.4 Setting Parameters Through the CLI

Parameters can also be changed from another terminal:

```bash
ros2 param set /node_name max_speed 2.0
```

The node must be running, and the parameter must be declared and available for modification.

---

## 7. Parameter Data Types

ROS 2 supports several parameter data types.

### 7.1 Supported Data Types

| Data type | Python example | ROS 2 parameter type |
|---|---|---|
| Boolean | `True` | `PARAMETER_BOOL` |
| Integer | `10` | `PARAMETER_INTEGER` |
| Double | `1.5` | `PARAMETER_DOUBLE` |
| String | `"robot"` | `PARAMETER_STRING` |
| Byte array | `b'\x01\x02'` | `PARAMETER_BYTE_ARRAY` |
| Boolean array | `[True, False]` | `PARAMETER_BOOL_ARRAY` |
| Integer array | `[1, 2, 3]` | `PARAMETER_INTEGER_ARRAY` |
| Double array | `[1.0, 2.0]` | `PARAMETER_DOUBLE_ARRAY` |
| String array | `["front", "rear"]` | `PARAMETER_STRING_ARRAY` |

ROS 2 parameters do not support arbitrary Python objects as parameter values.

### 7.2 Declaring Different Data Types

Example:

```python
self.declare_parameter('enabled', True)
self.declare_parameter('max_speed', 1.5)
self.declare_parameter('robot_name', 'turtlebot3')
self.declare_parameter('sensor_ids', [1, 2, 3])
```

The initial value normally determines the parameter type.

### 7.3 Type Consistency

Once a parameter has a type, ROS 2 normally enforces that type when the parameter is updated.

For example, an integer parameter cannot normally be changed to a string.

This helps prevent invalid configuration values.

---

## 8. Parameter Callbacks

Parameter callbacks allow a node to validate or react to parameter changes.

They are useful when a parameter controls important application behavior.

For example, a robot should not accept a negative maximum speed.

### 8.1 Why Use Parameter Callbacks?

Without validation, a parameter might receive an invalid value.

Examples:

- Negative robot speed
- Publishing frequency equal to zero
- Invalid sensor configuration
- Unsupported operating mode

Callbacks allow the node to reject invalid updates.

### 8.2 Parameter Validation Callback

The `add_on_set_parameters_callback()` method registers a callback that is invoked when parameters are being changed.

The callback receives a list of proposed parameter changes.

It must return a `SetParametersResult`.

Example:

```python
from rcl_interfaces.msg import SetParametersResult

def parameter_callback(self, parameters):

    for parameter in parameters:

        if parameter.name == 'max_speed':

            if parameter.value < 0.0:

                return SetParametersResult(
                    successful=False,
                    reason='Maximum speed cannot be negative'
                )

    return SetParametersResult(successful=True)
```

Register the callback:

```python
self.add_on_set_parameters_callback(
    self.parameter_callback
)
```

### 8.3 How the Callback Works

The process is:

1. A parameter update is requested.
2. ROS 2 invokes the registered callback.
3. The callback validates the proposed values.
4. The callback returns a success or failure result.
5. ROS 2 accepts or rejects the update based on the callback result and other applicable checks.

### 8.4 Important Callback Concepts

- The callback validates proposed values before they are committed.
- It should not assume that the parameter has already changed.
- It should return a `SetParametersResult`.
- Keep validation logic simple and avoid performing long-running operations inside the callback.
- If the parameter is accepted, the application may still need to update its internal behavior.

**Important:** A validation callback is not the same as a post-update event handler. Use the appropriate post-set callback mechanism when application logic must react after a successful update.

---

## 9. YAML Parameter Files

YAML files allow parameters to be configured outside the Python source code.

This is especially useful when the same node needs different configurations for different robots or environments.

### 9.1 Why Use YAML?

Instead of hardcoding values:

```python
self.declare_parameter('max_speed', 1.5)
self.declare_parameter('publish_rate', 2.0)
```

You can define them in a YAML file.

Benefits:

- Separate configuration from application code.
- Reuse configurations.
- Maintain different configurations for simulation and real robots.
- Change values without modifying Python source code.

### 9.2 YAML File Structure

Example `config/robot_params.yaml`:

```yaml
speed_publisher:
  ros__parameters:
    max_speed: 1.5
    publish_rate: 2.0
    enabled: true
    robot_name: "turtlebot3"
```

The top-level key identifies the node name.

The `ros__parameters` section contains the parameter values.

### 9.3 Loading a YAML File

A parameter YAML file can be passed when launching a node:

```bash
ros2 run package_name node_executable --ros-args --params-file config/robot_params.yaml
```

The node must declare compatible parameters for the supplied configuration.

### 9.4 YAML Files and Default Values

A parameter can have a default value in the Python source code and receive an override from YAML.

For example:

```python
self.declare_parameter('max_speed', 1.0)
```

If the YAML file provides:

```yaml
max_speed: 1.5
```

the node receives the overridden value during initialization.

The parameter declaration and the YAML configuration work together.

---

## 10. ROS 2 Parameter CLI

ROS 2 provides command-line tools to inspect and modify parameters.

These commands are useful when debugging a running node.

### 10.1 List Parameters

List all parameters declared by a node:

```bash
ros2 param list /node_name
```

### 10.2 Get a Parameter

Read a parameter value:

```bash
ros2 param get /node_name max_speed
```

### 10.3 Set a Parameter

Change a parameter:

```bash
ros2 param set /node_name max_speed 2.0
```

### 10.4 Describe a Parameter

Inspect parameter metadata:

```bash
ros2 param describe /node_name max_speed
```

The output can include the parameter type, description, read-only status, and declared constraints.

### 10.5 Dump Parameters

Save the parameters of a node to a YAML file:

```bash
ros2 param dump /node_name
```

Save to a specific file:

```bash
ros2 param dump /node_name > robot_params.yaml
```

### 10.6 Load Parameters

Load parameters from a YAML file into a running node:

```bash
ros2 param load /node_name robot_params.yaml
```

The node must expose the parameters and accept the requested updates.

### 10.7 Delete a Parameter

ROS 2 also provides a command to delete a parameter:

```bash
ros2 param delete /node_name parameter_name
```

Whether deletion is permitted depends on how the parameter was declared and the node's parameter configuration.

---

## 11. Parameter Overrides and Runtime Configuration

Parameter overrides allow a node to receive configuration values when it starts.

This makes it possible to reuse the same executable with different configurations.

### 11.1 What Is a Parameter Override?

An override is a value supplied externally that replaces the parameter's default value.

For example, the source code declares:

```python
self.declare_parameter('max_speed', 1.0)
```

But the node is started with:

```bash
ros2 run package_name node_executable --ros-args -p max_speed:=2.0
```

The node receives `2.0` instead of the default `1.0`.

### 11.2 Override Parameters Through the CLI

Use the `-p` argument:

```bash
ros2 run package_name node_executable --ros-args -p max_speed:=2.0
```

Multiple parameters can be overridden:

```bash
ros2 run package_name node_executable --ros-args \
  -p max_speed:=2.0 \
  -p publish_rate:=5.0 \
  -p enabled:=true
```

### 11.3 Override Parameters Through YAML

Instead of passing each parameter individually, provide a YAML file:

```bash
ros2 run package_name node_executable --ros-args --params-file config/robot_params.yaml
```

This is useful for larger configurations.

### 11.4 Startup Configuration vs. Runtime Configuration

There are two important configuration stages:

| Configuration | When it happens | Example |
|---|---|---|
| Startup override | When the node starts | CLI `-p` or YAML file |
| Runtime update | While the node is running | `ros2 param set` |

Startup overrides determine the initial parameter values.

Runtime updates modify parameter values after the node has started.

### 11.5 Runtime Configuration Requires Application Logic

Changing a parameter does not automatically change every part of a node's behavior.

For example, changing `publish_rate` does not automatically modify an existing timer.

The node must implement logic to respond to the new value.

This is why parameter callbacks and runtime configuration are important.

---

## 12. Practical ROS 2 Parameter Workflow

A typical development workflow looks like this:

1. Declare parameters in the node.
2. Define default values.
3. Retrieve parameter values.
4. Use the values in the node's functionality.
5. Add validation callbacks when necessary.
6. Create YAML files for external configuration.
7. Use CLI commands to inspect and modify parameters.
8. Implement runtime behavior updates when parameter values change.

### Example Parameter Lifecycle

```text
Node starts
    |
    v
Declare parameters
    |
    v
Apply parameter overrides
    |
    v
Read parameter values
    |
    v
Configure node behavior
    |
    v
Node runs
    |
    v
Runtime parameter update
    |
    v
Validation callback
    |
    v
Accept or reject update
    |
    v
Update application behavior
```

---

## 13. Important Concepts

| Concept | Description |
|---|---|
| Parameter | Configuration value associated with a node |
| Declaration | Making a parameter available on a node |
| Default value | Initial value defined by the developer |
| Override | External value that replaces the default |
| Parameter object | ROS 2 object containing parameter information |
| Descriptor | Metadata describing a parameter |
| Callback | Function invoked during parameter updates |
| YAML configuration | External file containing parameter values |
| Runtime update | Changing a parameter while a node is running |
| Parameter CLI | Command-line interface for parameter management |

---

## 14. Summary

ROS 2 parameters provide a standardized way to configure nodes.

They allow developers to:

- Define configurable values.
- Separate configuration from application code.
- Retrieve and modify values.
- Validate parameter updates.
- Load configuration from YAML files.
- Inspect and modify parameters using the ROS 2 CLI.
- Configure nodes at startup and during runtime.

Parameters are an important part of building reusable, configurable, and maintainable ROS 2 applications.

**Key takeaway:** Topics, services, and actions allow nodes to communicate. Parameters allow us to configure how individual nodes behave.