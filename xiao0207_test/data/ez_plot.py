#!/usr/bin/env python3
"""
绘制OSM地图文件中的轨迹，区分左右车道
该程序读取OSM文件并根据local_x和local_y字段绘制轨迹，按车道类型区分颜色
"""

import xml.etree.ElementTree as ET
import matplotlib.pyplot as plt
import numpy as np

def parse_osm_file(file_path):
    """
    解析OSM文件，提取带有local_x和local_y标签的节点
    """
    tree = ET.parse(file_path)
    root = tree.getroot()
    
    nodes = []
    
    for node in root.findall('node'):
        node_id = node.get('id')
        
        # 提取标签信息
        tags = {}
        for tag in node.findall('tag'):
            k = tag.get('k')
            v = tag.get('v')
            tags[k] = v
        
        # 检查是否有local_x和local_y标签
        if 'local_x' in 'tags' and 'local_y' in tags:
            try:
                local_x = float(tags['local_x'])
                local_y = float(tags['local_y'])
                
                nodes.append({
                    'id': node_id,
                    'x': local_x,
                    'y': local_y,
                    'lat': float(node.get('lat')),
                    'lon': float(node.get('lon'))
                })
            except ValueError:
                print(f"警告: 节点 {node_id} 的坐标无法转换为数字")
    
    return nodes

def extract_ways_with_nodes(file_path):
    """
    从OSM文件中提取ways及其对应的节点坐标
    """
    tree = ET.parse(file_path)
    root = tree.getroot()
    
    # 首先建立节点字典
    nodes_dict = {}
    for node in root.findall('node'):
        node_id = node.get('id')
        tags = {}
        for tag in node.findall('tag'):
            tags[tag.get('k')] = tag.get('v')
        
        if 'local_x' in tags and 'local_y' in tags:
            try:
                nodes_dict[node_id] = {
                    'x': float(tags['local_x']),
                    'y': float(tags['local_y'])
                }
            except ValueError:
                continue
    
    # 提取ways信息
    ways = []
    for way in root.findall('way'):
        way_id = way.get('id')
        
        # 获取组成way的节点
        coords_x = []
        coords_y = []
        
        for nd in way.findall('nd'):
            ref_id = nd.get('ref')
            if ref_id in nodes_dict:
                coords_x.append(nodes_dict[ref_id]['x'])
                coords_y.append(nodes_dict[ref_id]['y'])
        
        # 获取way的标签
        tags = {}
        for tag in way.findall('tag'):
            k = tag.get('k')
            v = tag.get('v')
            tags[k] = v
        
        if coords_x and coords_y:  # 只添加有有效坐标的way
            ways.append({
                'id': way_id,
                'coords_x': coords_x,
                'coords_y': coords_y,
                'tags': tags
            })
    
    return ways

def draw_map_with_lane_colors_and_direction(file_path):
    """
    绘制OSM地图，区分左右车道颜色，并显示方向箭头
    """
    ways = extract_ways_with_nodes(file_path)
    
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # 定义颜色映射
    role_color_map = {
        'centerline': 'black',  # 中心线
        'left': 'blue',         # 左车道边界
        'right': 'red'          # 右车道边界
    }
    
    # 处理relations来确定way的角色
    tree = ET.parse(file_path)
    root = tree.getroot()
    
    relation_members = {}  # 存储relation中way的角色
    
    for relation in root.findall('relation'):
        rel_id = relation.get('id')
        members = {}
        for member in relation.findall('member[@type="way"]'):
            way_ref = member.get('ref')
            role = member.get('role')
            members[way_ref] = role
        relation_members.update(members)
    
    # 绘制ways
    for way in ways:
        way_id = way['id']
        coords_x = way['coords_x']
        coords_y = way['coords_y']
        tags = way['tags']
        
        # 确定way的角色（来自relation）
        role = relation_members.get(way_id, 'unknown')
        
        # 根据角色选择颜色
        color = role_color_map.get(role, 'gray')  # 默认灰色
        
        # 根据way类型进一步区分样式
        way_type = tags.get('type', 'unknown')
        way_subtype = tags.get('subtype', 'unknown')
        
        linestyle = '-'
        linewidth = 2
        
        if way_subtype == 'dashed':
            linestyle = '--'
        
        ax.plot(coords_x, coords_y, color=color, linestyle=linestyle, linewidth=linewidth, 
               label=f"{role}" if role != 'unknown' else f"way-{way_id}")
        
        # 添加方向箭头 - 在路径的前1/3处添加箭头
        if len(coords_x) >= 2:
            num_arrows = min(len(coords_x) // 4, 3)  # 最多画3个箭头
            step = max(1, len(coords_x) // (num_arrows + 1))
            
            for i in range(step, len(coords_x), step):
                if i < len(coords_x) - 1:
                    x1, y1 = coords_x[i], coords_y[i]
                    x2, y2 = coords_x[i+1], coords_y[i+1]
                    
                    # 计算方向向量
                    dx = x2 - x1
                    dy = y2 - y1
                    
                    # 归一化向量并缩放
                    length = np.sqrt(dx**2 + dy**2)
                    if length > 0:
                        dx = dx / length * 5  # 缩放到合适大小
                        dy = dy / length * 5
                        
                        # 绘制箭头
                        ax.arrow(x1, y1, dx, dy, head_width=3, head_length=2, 
                                fc=color, ec=color, alpha=0.7)

    # 标注初始位置和目标位置
    # 根据日志中的信息
    initial_pos = (-2127.030029, 204.578201)
    goal_pos = (-2231.396240, 190.326950)
    
    ax.scatter(initial_pos[0], initial_pos[1], color='green', s=100, marker='o', 
              label='Initial Position', zorder=5)
    ax.scatter(goal_pos[0], goal_pos[1], color='red', s=100, marker='x', 
              label='Goal Position', zorder=5)
    
    # 添加文字标注
    ax.annotate('Initial\n(-2127, 204.6)', xy=initial_pos, xytext=(initial_pos[0]+20, initial_pos[1]+10),
                arrowprops=dict(arrowstyle='->', color='green'), fontsize=10, color='green')
    
    ax.annotate('Goal\n(-2231, 190.3)', xy=goal_pos, xytext=(goal_pos[0]-20, goal_pos[1]+10),
                arrowprops=dict(arrowstyle='->', color='red'), fontsize=10, color='red')

    ax.set_xlabel('Local X (m)')
    ax.set_ylabel('Local Y (m)')
    ax.set_title('OSM Map Visualization with Direction Arrows\nBlack=centerline, Blue=left boundary, Red=right boundary\nGreen circle=Initial pos, Red cross=Goal pos')
    ax.grid(True, alpha=0.3)
    
    # 添加图例（去除重复项）
    handles, labels = ax.get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    ax.legend(by_label.values(), by_label.keys())
    
    # 设置等比例轴
    ax.axis('equal')
    
    plt.tight_layout()
    plt.show()

def simple_draw_with_colors(file_path):
    """
    简化版本，根据way ID区分车道颜色
    """
    tree = ET.parse(file_path)
    root = tree.getroot()
    
    # 提取所有节点
    nodes_dict = {}
    for node in root.findall('node'):
        node_id = node.get('id')
        tags = {}
        for tag in node.findall('tag'):
            tags[tag.get('k')] = tag.get('v')
        
        if 'local_x' in tags and 'local_y' in tags:
            try:
                nodes_dict[node_id] = {
                    'x': float(tags['local_x']),
                    'y': float(tags['local_y'])
                }
            except ValueError:
                continue
    
    # 提取ways并按ID分配颜色
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # 预定义颜色方案
    colors = ['black', 'blue', 'red']  # 分别对应中心线、左边界、右边界
    way_ids = ['4', '5', '6']  # 对应way ID 4, 5, 6
    
    for i, way in enumerate(root.findall('way')):
        way_id = way.get('id')
        coords_x = []
        coords_y = []
        
        for nd in way.findall('nd'):
            ref_id = nd.get('ref')
            if ref_id in nodes_dict:
                coords_x.append(nodes_dict[ref_id]['x'])
                coords_y.append(nodes_dict[ref_id]['y'])
        
        if coords_x and coords_y:
            # 根据way ID分配颜色
            if way_id == '4':
                color = 'black'
                label = 'Center Line (Way 4)'
            elif way_id == '5':
                color = 'blue'
                label = 'Left Boundary (Way 5)'
            elif way_id == '6':
                color = 'red'
                label = 'Right Boundary (Way 6)'
            else:
                color_idx = int(way_id) - 1 if way_id.isdigit() else min(i, len(colors)-1)
                color = colors[color_idx % len(colors)] if color_idx < len(colors) else 'gray'
                label = f'Way {way_id}'
            
            # 获取标签信息
            tags = {}
            for tag in way.findall('tag'):
                tags[tag.get('k')] = tag.get('v')
            
            linestyle = '-' if tags.get('subtype') == 'solid' else '--'
            linewidth = 2
            
            ax.plot(coords_x, coords_y, color=color, linestyle=linestyle, linewidth=linewidth, label=label)
            
            # 添加方向箭头 - 在路径的每4个点之间添加箭头
            if len(coords_x) >= 2:
                num_arrows = min(len(coords_x) // 4, 5)  # 最多画5个箭头
                step = max(1, len(coords_x) // (num_arrows + 1))
                
                for j in range(step, len(coords_x), step):
                    if j < len(coords_x) - 1:
                        x1, y1 = coords_x[j], coords_y[j]
                        x2, y2 = coords_x[j+1], coords_y[j+1]
                        
                        # 计算方向向量
                        dx = x2 - x1
                        dy = y2 - y1
                        
                        # 归一化向量并缩放
                        length = np.sqrt(dx**2 + dy**2)
                        if length > 0:
                            dx = dx / length * 5  # 缩放到合适大小
                            dy = dy / length * 5
                            
                            # 绘制箭头
                            ax.arrow(x1, y1, dx, dy, head_width=2, head_length=1.5, 
                                    fc=color, ec=color, alpha=0.6)

    # 标注初始位置和目标位置
    # 根据日志中的信息
    initial_pos = (-2127.030029, 204.578201)
    goal_pos = (-2231.396240, 190.326950)
    
    ax.scatter(initial_pos[0], initial_pos[1], color='green', s=100, marker='o', 
              label='Initial Position', zorder=5)
    ax.scatter(goal_pos[0], goal_pos[1], color='red', s=100, marker='x', 
              label='Goal Position', zorder=5)
    
    # 添加文字标注
    ax.annotate('Initial\n(-2127, 204.6)', xy=initial_pos, xytext=(initial_pos[0]+20, initial_pos[1]+10),
                arrowprops=dict(arrowstyle='->', color='green'), fontsize=10, color='green')
    
    ax.annotate('Goal\n(-2231, 190.3)', xy=goal_pos, xytext=(goal_pos[0]-20, goal_pos[1]+10),
                arrowprops=dict(arrowstyle='->', color='red'), fontsize=10, color='red')

    ax.set_xlabel('Local X (m)')
    ax.set_ylabel('Local Y (m)')
    ax.set_title('OSM Map Visualization with Direction Arrows\nBlack=centerline, Blue=left boundary, Red=right boundary\nGreen circle=Initial pos, Red cross=Goal pos')
    ax.grid(True, alpha=0.3)
    
    ax.legend()
    
    # 设置等比例轴
    ax.axis('equal')
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    # 文件路径
    osm_file_path = "/home/xxt/armbo_ws/data/one_line_map.osm"  # 修改了文件名
    
    try:
        # 使用增强版本，显示方向箭头
        draw_map_with_lane_colors_and_direction(osm_file_path)
    except FileNotFoundError:
        print(f"错误: 找不到文件 {osm_file_path}")
        print("请确认文件路径是否正确")
    except Exception as e:
        print(f"处理文件时发生错误: {str(e)}")