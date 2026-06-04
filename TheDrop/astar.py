import config
import heapq

class AStar:
    def __init__(self, grid):
        """初始化A*算法"""
        self.grid = grid
    
    def plan(self, start, goal, other_droplets=[]):
        """规划路径
        参数:
            start: (x, y) 起点坐标
            goal: (x, y) 目标坐标
            other_droplets: 其他液滴列表，用于间距校验
        返回:
            路径列表，或None表示规划失败
        """
        # 检查起点和目标是否有效
        if not (self.grid.is_valid(start[0], start[1]) and self.grid.is_valid(goal[0], goal[1])):
            return None
        
        # 检查起点和终点是否相同
        if start == goal:
            return []
        
        # 检查目标是否为硬故障
        if self.grid.get_weight(goal[0], goal[1]) >= config.WEIGHT_HARD:
            return None
        
        # 初始化开放列表和关闭列表
        open_list = []
        closed_list = set()
        
        # 记录父节点
        came_from = {}
        
        # 记录g值和f值
        g_score = {start: 0}
        f_score = {start: self.heuristic(start, goal)}
        
        # 将起点加入开放列表
        heapq.heappush(open_list, (f_score[start], start))
        
        # 四连通方向
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        
        while open_list:
            # 取出f值最小的节点
            current_f, current = heapq.heappop(open_list)
            
            # 到达目标
            if current == goal:
                return self.reconstruct_path(came_from, current)
            
            # 加入关闭列表
            closed_list.add(current)
            
            # 遍历相邻节点
            for dx, dy in directions:
                neighbor = (current[0] + dx, current[1] + dy)
                
                # 检查邻居是否有效
                if not self.grid.is_valid(neighbor[0], neighbor[1]):
                    continue
                
                # 检查邻居是否为硬故障
                weight = self.grid.get_weight(neighbor[0], neighbor[1])
                if weight >= config.WEIGHT_HARD:
                    continue
                
                # 检查多液滴间距约束
                if not self.check_droplet_distance(neighbor, other_droplets):
                    continue
                
                # 计算新的g值
                new_g = g_score[current] + 1.0 * weight
                
                # 如果邻居在关闭列表中且新g值不更小，跳过
                if neighbor in closed_list and new_g >= g_score.get(neighbor, float('inf')):
                    continue
                
                # 如果邻居不在开放列表中，或新g值更小
                if new_g < g_score.get(neighbor, float('inf')):
                    # 更新父节点
                    came_from[neighbor] = current
                    # 更新g值和f值
                    g_score[neighbor] = new_g
                    f_score[neighbor] = new_g + self.heuristic(neighbor, goal)
                    # 将邻居加入开放列表
                    heapq.heappush(open_list, (f_score[neighbor], neighbor))
        
        # 无法找到路径
        return None
    
    def heuristic(self, pos, goal):
        """计算曼哈顿距离启发函数"""
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])
    
    def reconstruct_path(self, came_from, current):
        """重建路径"""
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        # 移除起点，因为液滴已经在起点
        if path:
            path.pop(0)
        return path
    
    def check_droplet_distance(self, pos, other_droplets):
        """检查液滴间距约束"""
        for droplet in other_droplets:
            droplet_pos = droplet.get_position()
            # 计算曼哈顿距离
            distance = abs(pos[0] - droplet_pos[0]) + abs(pos[1] - droplet_pos[1])
            if distance < config.MIN_DROPLET_DISTANCE:
                return False
            # 检查液滴的下一步位置
            next_step = droplet.get_next_step()
            if next_step:
                distance = abs(pos[0] - next_step[0]) + abs(pos[1] - next_step[1])
                if distance < config.MIN_DROPLET_DISTANCE:
                    return False
        return True