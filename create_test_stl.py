#!/usr/bin/env python3
"""
创建测试用的 STL 文件（一个简单的立方体）
"""

import numpy as np
from stl import mesh

def create_cube_stl(filename: str, size: float = 10.0):
    """
    创建一个立方体的 STL 文件
    
    Args:
        filename: 输出文件名
        size: 立方体边长
    """
    # 定义立方体的 8 个顶点
    vertices = np.array([
        [0, 0, 0],           # 0
        [size, 0, 0],        # 1
        [size, size, 0],     # 2
        [0, size, 0],        # 3
        [0, 0, size],        # 4
        [size, 0, size],     # 5
        [size, size, size],  # 6
        [0, size, size],     # 7
    ])
    
    # 定义 12 个三角形面（每个面 2 个三角形）
    faces = np.array([
        # 底面 (z=0)
        [0, 2, 1],
        [0, 3, 2],
        # 顶面 (z=size)
        [4, 5, 6],
        [4, 6, 7],
        # 前面 (y=0)
        [0, 1, 5],
        [0, 5, 4],
        # 后面 (y=size)
        [2, 3, 7],
        [2, 7, 6],
        # 左面 (x=0)
        [0, 4, 7],
        [0, 7, 3],
        # 右面 (x=size)
        [1, 2, 6],
        [1, 6, 5],
    ])
    
    # 创建网格
    cube = mesh.Mesh(np.zeros(faces.shape[0], dtype=mesh.Mesh.dtype))
    
    for i, face in enumerate(faces):
        for j in range(3):
            cube.vectors[i][j] = vertices[face[j], :]
    
    # 保存 STL 文件
    cube.save(filename)
    print(f"✅ 测试立方体 STL 文件已创建: {filename}")
    print(f"   边长: {size} mm")
    print(f"   三角形数: {len(faces)}")


def create_sphere_stl(filename: str, radius: float = 5.0, segments: int = 16):
    """
    创建一个球体的 STL 文件
    
    Args:
        filename: 输出文件名
        radius: 球体半径
        segments: 分段数（越大越精细）
    """
    # 生成球体顶点
    vertices = []
    faces = []
    
    # 添加顶点
    for i in range(segments + 1):
        lat = np.pi * i / segments
        for j in range(segments):
            lon = 2 * np.pi * j / segments
            x = radius * np.sin(lat) * np.cos(lon)
            y = radius * np.sin(lat) * np.sin(lon)
            z = radius * np.cos(lat)
            vertices.append([x, y, z])
    
    vertices = np.array(vertices)
    
    # 生成面
    for i in range(segments):
        for j in range(segments):
            # 当前行的索引
            current = i * segments + j
            next_j = i * segments + (j + 1) % segments
            # 下一行的索引
            below = (i + 1) * segments + j
            below_next = (i + 1) * segments + (j + 1) % segments
            
            # 两个三角形
            if i > 0:
                faces.append([current, below, next_j])
            if i < segments - 1:
                faces.append([next_j, below, below_next])
    
    faces = np.array(faces)
    
    # 创建网格
    sphere = mesh.Mesh(np.zeros(faces.shape[0], dtype=mesh.Mesh.dtype))
    
    for i, face in enumerate(faces):
        for j in range(3):
            sphere.vectors[i][j] = vertices[face[j], :]
    
    # 保存 STL 文件
    sphere.save(filename)
    print(f"✅ 测试球体 STL 文件已创建: {filename}")
    print(f"   半径: {radius} mm")
    print(f"   三角形数: {len(faces)}")


if __name__ == "__main__":
    # 创建测试文件
    create_cube_stl("test_cube.stl", size=20.0)
    print()
    create_sphere_stl("test_sphere.stl", radius=10.0, segments=20)
