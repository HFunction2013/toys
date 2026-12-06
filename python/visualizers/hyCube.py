import numpy as np
import matplotlib.pyplot as plt
from itertools import product
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D

# ========== 1. 生成 n 维超立方体 ==========
def hypercube_vertices(n):
    """n 维立方体的 2^n 个顶点"""
    return np.array(list(product([-1, 1], repeat=n)), dtype=float)

def hypercube_edges(vertices):
    """找所有边：两个顶点只差一个坐标"""
    edges = []
    n = vertices.shape[1]
    for i in range(len(vertices)):
        for j in range(i + 1, len(vertices)):
            if np.sum(np.abs(vertices[i] - vertices[j])) == 2:
                edges.append((i, j))
    return edges

# ========== 2. n 维旋转矩阵 ==========
def rotation_matrix_nd(n, axis_pairs, angles):
    """
    对 n 维空间做多个平面旋转
    axis_pairs: [(i,j), (k,l), ...] 旋转平面
    angles: 对应角度列表
    """
    R = np.eye(n)
    for (i, j), theta in zip(axis_pairs, angles):
        c, s = np.cos(theta), np.sin(theta)
        # 在 i-j 平面旋转
        R_ij = np.eye(n)
        R_ij[i, i] = c
        R_ij[i, j] = -s
        R_ij[j, i] = s
        R_ij[j, j] = c
        R = R_ij @ R
    return R

# ========== 3. 投影到 3D ==========
def project_to_3d(vertices, R, d=3.0):
    """
    先旋转，再透视投影到前 3 维
    d: 透视距离（越大越接近正交投影）
    """
    rotated = vertices @ R.T
    # 透视投影：用第 4 维（如果有）做透视
    if rotated.shape[1] > 3:
        w = rotated[:, 3]
        scale = d / (d - w)
        return rotated[:, :3] * scale[:, None]
    else:
        return rotated[:, :3]

# ========== 4. 主函数：动画 ==========
def animate_hypercube(n=4, frames=200, interval=50, save_gif=False):
    """
    旋转 n 维超立方体并投影到 3D
    n: 维度（>=4）
    frames: 动画帧数
    interval: 每帧间隔（毫秒）
    """
    # 生成顶点和边
    vertices = hypercube_vertices(n)
    edges = hypercube_edges(vertices)
    
    # 定义旋转平面（两两旋转，覆盖所有维度）
    axis_pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            axis_pairs.append((i, j))
    
    # 每个平面一个角速度（随机但对称）
    speeds = np.random.uniform(0.3, 1.2, len(axis_pairs))
    
    # 创建 3D 图
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    # 初始化：画顶点和边
    proj = project_to_3d(vertices, np.eye(n))
    lines = [ax.plot([], [], [], 'o-', markersize=2, 
                     linewidth=0.8, alpha=0.7)[0] for _ in edges]
    points = ax.scatter([], [], [], s=5, c='cyan', alpha=0.8)
    
    # 设置坐标范围
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-2.5, 2.5)
    ax.set_zlim(-2.5, 2.5)
    ax.set_box_aspect([1, 1, 1])
    ax.set_title(f'{n}D Hypercube Projection to 3D')
    ax.grid(True)
    
    # 动画更新函数
    def update(frame):
        t = frame / frames * 2 * np.pi
        angles = [speed * t for speed in speeds]
        R = rotation_matrix_nd(n, axis_pairs, angles)
        
        proj = project_to_3d(vertices, R)
        
        # 更新边
        for line, (i, j) in zip(lines, edges):
            line.set_data([proj[i, 0], proj[j, 0]], 
                         [proj[i, 1], proj[j, 1]])
            line.set_3d_properties([proj[i, 2], proj[j, 2]])
        
        # 更新顶点
        points._offsets3d = (proj[:, 0], proj[:, 1], proj[:, 2])
        
        return lines + [points]
    
    # 创建动画
    anim = FuncAnimation(fig, update, frames=frames, 
                         interval=interval, blit=True)
    
    if save_gif:
        anim.save(f'hypercube_{n}d.gif', writer='pillow', fps=20)
        print(f"已保存 hypercube_{n}d.gif")
    else:
        plt.show()
    
    return anim

# ========== 5. 运行 ==========
if __name__ == "__main__":
    animate_hypercube(n=int(input()), frames=200, interval=50)
