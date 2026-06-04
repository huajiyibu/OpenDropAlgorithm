class Droplet:
    def __init__(self, droplet_id, x, y):
        """初始化液滴对象"""
        self.id = droplet_id
        self.x = x
        self.y = y
        self.target_x = None
        self.target_y = None
        self.path = []  # 路径队列
        self.status = "idle"  # idle, moving, stuck, finished
        self.trail = []  # 轨迹记录
        self.last_replan_time = 0  # 上次重规划时间
    
    def set_position(self, x, y):
        """设置液滴位置"""
        # 记录轨迹
        self.trail.append((self.x, self.y))
        # 限制轨迹长度
        if len(self.trail) > 20:
            self.trail.pop(0)
        # 更新位置
        self.x = x
        self.y = y
    
    def set_target(self, target_x, target_y):
        """设置目标位置"""
        self.target_x = target_x
        self.target_y = target_y
    
    def set_path(self, path):
        """设置路径队列"""
        self.path = path.copy()
        if path:
            self.status = "moving"
        else:
            self.status = "idle"
    
    def clear_path(self):
        """清空路径队列"""
        self.path = []
        self.status = "idle"
    
    def get_next_step(self):
        """获取下一步位置"""
        if self.path:
            return self.path[0]
        return None
    
    def move_next(self):
        """执行下一步移动"""
        if self.path:
            next_pos = self.path.pop(0)
            self.set_position(next_pos[0], next_pos[1])
            # 检查是否到达目标
            if self.x == self.target_x and self.y == self.target_y:
                self.status = "finished"
                self.path = []
            return True
        return False
    
    def set_status(self, status):
        """设置液滴状态"""
        self.status = status
    
    def get_position(self):
        """获取当前位置"""
        return (self.x, self.y)
    
    def get_target(self):
        """获取目标位置"""
        return (self.target_x, self.target_y)
    
    def is_at_target(self):
        """检查是否到达目标"""
        return self.x == self.target_x and self.y == self.target_y
    
    def reset(self, x, y):
        """重置液滴状态"""
        self.x = x
        self.y = y
        self.target_x = None
        self.target_y = None
        self.path = []
        self.status = "idle"
        self.trail = []