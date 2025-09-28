# Master Controller
ROS2 Master Controller Node Repository (Team Elite)

## Main Contributor
Nivetha Saravanan ([niv9244s](https://git.hs-coburg.de/niv9244s))

## Component Description
The Master Controller component is responsible for managing the vehicle's operational state based on inputs from the OptiTrack sensors, V2X receiver, Trajectory Planning, and Door Operation components. It evaluates when the vehicle should remain idle, begin boarding, or start driving.

The controller activates once it receives initial position data. When the first student is detected at the boarding area, the controller transitions the vehicle state to Boarding. After boarding is confirmed complete and the traffic signal is green, it updates the state to Driving. If the signal is red or boarding hasn't been triggered, the vehicle remains in the Idle state.

The current vehicle state is shared with the Trajectory Planner, Path Planner and the Communication component to ensure synchronized behavior across the system. The possible states are:

  - Idle: Vehicle is stationary and not ready to move.

  - Boarding: Vehicle is in the process of allowing a student to board.
 
  - Driving: Vehicle is in motion after boarding is completed and safe conditions are met.

  
<div align="center">
    <img src="master_controller.png" alt="Master Control Node" title="Master Control Node">
</div>

## Criteria C1.1: User Story - State Machine
C1.1 As the Master Controller component, I want to receive position and orientation information from the Opti Track sensors, the traffic signal state from the V2X component, and the student boarding status from the Trajectory Planning component and Door operation component, so that I can evaluate the vehicle's current state and publish it to the Communication component for safe and coordinated vehicle behavior.

AC1: If the subscribing topic /pose_modelcars is received for the first time, the Master Controller must start evaluating vehicle state conditions.

AC2: If the subscribing topic /student_location receives the value "First Student" (indicating that the first student location is reached), the Master Controller must publish /vehicle_state = Boarding.

AC3: If the subscribing topic /signal_state is True (indicating a green signal and safe to proceed) and the boarding state has not yet been triggered, the Master Controller must publish /vehicle_state = Driving.

AC4: If the subscribing topic /signal_state is False (indicating a red signal and not safe to proceed) and the boarding state has not yet been triggered, the Master Controller must publish /vehicle_state = Idle.

AC5: If the subscribing topic /boarding_completed receives a True value (indicating that boarding has been completed and the door is closed), the Master Controller must publish /vehicle_state = Driving.


## Table of Contents
- [Nodes](#nodes)
- [RQT_graph](#rqt_graph)
- [Installation](#installation)
- [Usage](#usage)
- [Testing](#testing)
- [License](#license)

## Nodes
## Node: `master_control_node`


The `master_control_node` is responsible for managing the vehicle’s **state transitions** based on real-time signals from multiple components of the autonomous pupil transport. This node ensures that the vehicle responds appropriately to boarding status, road signal conditions, and vehicle pose information. The vehicle state is prioritized in the order: **Boarding**, then **Driving**, and by default, **Idle**.


- **Subscribes to**:
  - `/pose_modelcars` — vehicle pose and orientation from **OptiTrack**
  - `/signal_state` — road signal light status from **V2X** (`True` = Green 🟢 , `False` = Red 🔴 )
  - `/student_location` — signal from **Trajectory Planner** indicating that a student location has been reached
  - `/boarding_completed` — confirmation from **Door Operation** that the student has boarded and the door is closed

- **Publishes to**:
  - `/vehicle_state` — current operational state of the vehicle:
    - `Idle` 
    - `Boarding` 
    - `Driving` 

- **State Transition Logic**:
  1. Evaluation begins **only after** receiving pose data from `/pose_modelcars`.
  2. If `/student_location` receives `"First Student"` → publish `Boarding`
  3. If `/boarding_completed` is `True` → publish `Driving`
  4. If **boarding is not triggered**:
     - If `/signal_state = True` (Green) → publish `Driving`
     - If `/signal_state = False` (Red) → publish `Idle`


### Topics

| **Topic Name**         | **Direction** | **Message Type**             | **Description** |
|------------------------|---------------|-------------------------------|-----------------|
| `/pose_modelcars`      | Input (Subscribe) | `mocap_msgs/RigidBodies`   | Subscribes to pose and orientation data from the OptiTrack system; evaluation begins after this message is received. |
| `/signal_state`        | Input (Subscribe) | `std_msgs/Bool`           | Subscribes to traffic light status from V2X. `True` = Green (safe to drive), `False` = Red (not safe to drive). |
| `/student_location`    | Input (Subscribe) | `std_msgs/String`          | Receives a signal from the Trajectory Planner indicating that the vehicle has reached the first student’s location; triggers the Boarding state when the message is "First Student". the boarding state. |
| `/boarding_completed`  | Input (Subscribe) | `std_msgs/Bool`            | Receives confirmation that the student has boarded and door is closed, enabling Driving state. |
| `/vehicle_state`       | Output (Publish)   | `std_msgs/String`          | Publishes the vehicle's current state (Idle, Boarding, or Driving) to the Communication component. |


## RQT_graph
The following `rqt_graph` represents the communication flow between ROS 2 topics and the `master_control_node`, which manages the vehicle’s state transitions.

<div align="center">
    <img src="rqt_graph.png">
</div>

## Installation
1. Clone the repository:
```bash
git clone https://git.hs-coburg.de/The_ELITE/TheElite_Master_Controller.git
```
2. Build the package:
```bash
 colcon build --packages-select master_controller
```
3. Source the workspace:
```bash
 source install/setup.bash
```

## Usage
### Launching the Nodes
To launch all of the nodes in lateral control package, run the following command:

```bash
ros2 run master_controller master_controller.launch.py
```

## Testing
### Unit Tests
To run the unit tests for this package, use the following command:

```bash
colcon test --packages-select master_controller
```

## License

This project is licensed under the **Apache 2.0 License** - see the [LICENSE](LICENSE) file for details.
