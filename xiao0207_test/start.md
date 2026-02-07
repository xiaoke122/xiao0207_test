# 1.安装

## 1.1ros2安装

根据以下网站安装ros2 https://fishros.com/d2lros2/#/

或者输入以下安装ros2

```
echo "deb [arch=$(dpkg --print-architecture)] https://repo.huaweicloud.com/ros2/ubuntu/ $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

sudo apt install curl gnupg2 -y
curl -s https://gitee.com/ohhuo/rosdistro/raw/master/ros.asc | sudo apt-key add -

sudo apt update

sudo apt install ros-humble-desktop

sudo apt install python3-argcomplete -y

echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc

sudo apt-get install python3-colcon-common-extensions

source /opt/ros/humble/setup.bash

source ~/.bashrc

```

## 1.2环境安装

### 1.2.1方式一

单独安装

```shell
sudo apt install ros-humble-autoware-core
sudo apt install ros-humble-autoware-cmake
sudo apt install ros-humble-ros2-socketcan
sudo apt install ros-humble-udp-driver
sudo apt install ros-humble-asio-cmake-module 
sudo apt install libprotobuf-dev 
sudo apt install ros-humble-autoware-sensing-msgs
sudo apt install ros-humble-mapviz
sudo apt install ros-humble-tile-map
sudo apt install ros-humble-multires-image
sudo apt install ros-humble-xacro 
sudo apt install ros-humble-velodyne-description 
sudo apt install ros-humble-autoware-gnss-poser
# ur机械臂 + gazebo 仿真
sudo apt install ros-humble-ur-description
sudo apt install ros-humble-ros2-control
sudo apt install ros-humble-ros2-controllers
sudo apt install ros-humble-gazebo-ros2-control
sudo apt install ros-humble-joint-state-broadcaster
sudo apt install ros-humble-joint-trajectory-controller

```

### 1.2.2方式二

运行指令，若报错则需科学上网，也可以用rosdepc

```
cd armbo_ws/
rosdep update
rosdep install --from-paths . --ignore-src -r -y
```

使用rosdepc，安装链接：

https://blog.csdn.net/qq_49724550/article/details/150143943?ops_request_misc=&request_id=&biz_id=102&utm_term=rosdepc%E5%AE%89%E8%A3%85&utm_medium=distribute.pc_search_result.none-task-blog-2~all~sobaiduweb~default-1-150143943.142

```
cd armbo_ws/
rosdepc update
rosdepc install --from-paths . --ignore-src -r -y
```

# 2.使用

编译项目

```
colcon build --path ./3rdparty/autoware/autoware_fake_test_node/
colcon build --path ./3rdparty/autoware/tier4_external_api_msgs/
colcon build --path ./3rdparty/autoware/tier4_simulation_msgs/
. install/setup.bash

colcon build --path ./3rdparty/autoware/dummy_perception_publisher/
colcon build --path ./3rdparty/autoware/autoware_map_based_prediction/
colcon build --path ./3rdparty/autoware/visualization/*
colcon build --path ./3rdparty/autoware/visualization/autoware_overlay_rviz_plugin/*
colcon build --path ./autodrive/autodrive_launch/
colcon build --path ./autodrive/diff_drive_control/
colcon build --path ./autodrive/path_optimizer/
colcon build --path ./autodrive/armbo_simulator/
colcon build --path ./autodrive/tools/one_line_map/
colcon build --path ./autodrive/armbo_description/
. install/setup.bash

colcon build --path ./autodrive/cloud/
colcon build --path ./autodrive/drivers/*
. install/setup.bash 
```



开一个终端

```
cd armbo_ws/
. install/setup.bash 
ros2 launch autodrive_launch launch_rviz.launch.py 
```

再开另一个终端

```
cd armbo_ws/
. install/setup.bash 
ros2 launch autodrive_launch simple_autodrive.launch.py 
```

rviz中选择车辆起始点（2d Pose Estimate）， 途经点（2D checkpoint Pose)，选择完成后。

点击 右侧accept start , 打开autoware control, 将车辆与mpc控制器连接，模式选择Auto。



# <span span style="color:red;background:背景颜色;font-size:18;font-family:微软雅黑;">**3.注意**</span>

看不到地图时，可以在终端查看地图坐标

```sh
ros2 topic echo /map/vector_map_marker 
```

```sh
header:
    stamp:
      sec: 0
      nanosec: 0
    frame_id: map
  ns: traffic_light_reg_elem_id
  id: 33
  type: 9
  action: 0
  pose:
    position:
      x: 45027.48313254144
      y: -238.82192391948774
      z: 19.383
```

在rviz中修改观察者坐标，修改到x为45027，y为-238



# 4.使用新的地图

修改启动文件，路径：

```
~/armbo_ws/autodrive/autodrive_launch/launch/simple_autodrive.launch.py
```

修改下面地图路径，也可以选择将地图点云解注释。

```python
# --------- map -----------
map = IncludeLaunchDescription(
    XMLLaunchDescriptionSource([FindPackageShare('autoware_core_map'), '/launch/autoware_core_map.launch.xml']),
    launch_arguments={
        'lanelet2_map_path': [src_dir, '/data/map/sample-map-planning/lanelet2_map.osm'],
        'map_projector_info_path': [src_dir, '/data/map/sample-map-planning/map_projector_info.yaml'],
        # 'pointcloud_map_path': [src_dir, "/data/map/sample-map-planning/pointcloud_map.pcd"],
        'pointcloud_map_path': [],
        'pointcloud_map_metadata_path': [],
    }.items()
)
```

修改完后记得build ， install，再重新运行

```
colcon build --path ./autodrive/autodrive_launch/
. install/setup.bash 
ros2 launch autodrive_launch simple_autodrive.launch.py 
```





# 5.其他

```shell
rm -rf ~/.config/ros.org/rqt_gui.ini # rqt重置，用于安装新的插件

scp -r armbo_ws/ forlinx@192.168.1.178:~/external_disk/mv # 拷贝文件

ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

