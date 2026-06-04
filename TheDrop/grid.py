import config

class Grid:
    def __init__(self):
        """初始化网格数据模型"""
        # 初始化网格状态：0=正常, 1=软故障, 2=硬故障
        self.grid = [[0 for _ in range(config.GRID_ROWS)] for _ in range(config.GRID_COLS)]
        # 初始化软故障权重，默认为软故障最小值
        self.soft_weights = [[config.WEIGHT_SOFT_MIN for _ in range(config.GRID_ROWS)] for _ in range(config.GRID_COLS)]
        # 绝对清洁模式：开启时软故障也视为不可通行
        self.absolutely_clean = False
    
    def get_weight(self, x, y):
        """获取指定位置的实时权重值"""
        if not self.is_valid(x, y):
            return config.WEIGHT_HARD
        
        status = self.grid[x][y]
        if status == 0:  # 正常
            return config.WEIGHT_NORMAL
        elif status == 1:  # 软故障
            # 如果开启绝对清洁模式，软故障也视为不可通行
            if self.absolutely_clean:
                return config.WEIGHT_HARD
            return self.soft_weights[x][y]
        else:  # 硬故障
            return config.WEIGHT_HARD
    
    def set_status(self, x, y, status):
        """设置指定位置的状态"""
        if self.is_valid(x, y):
            self.grid[x][y] = status
    
    def toggle_status(self, x, y):
        """循环切换指定位置的状态：正常→软故障→硬故障"""
        if self.is_valid(x, y):
            self.grid[x][y] = (self.grid[x][y] + 1) % 3
    
    def set_soft_weight(self, x, y, weight):
        """设置软故障节点的权重值"""
        if self.is_valid(x, y) and self.grid[x][y] == 1:
            self.soft_weights[x][y] = max(config.WEIGHT_SOFT_MIN, min(config.WEIGHT_SOFT_MAX, weight))
    
    def interpolate_soft_weight(self, x, y, target_weight, steps=10):
        """平滑过渡软故障权重值"""
        if not self.is_valid(x, y) or self.grid[x][y] != 1:
            return
        
        current_weight = self.soft_weights[x][y]
        step = (target_weight - current_weight) / steps
        for i in range(steps):
            self.soft_weights[x][y] = current_weight + step * (i + 1)
    
    def is_valid(self, x, y):
        """检查坐标是否有效"""
        return 0 <= x < config.GRID_COLS and 0 <= y < config.GRID_ROWS
    
    def get_status(self, x, y):
        """获取指定位置的状态"""
        if self.is_valid(x, y):
            return self.grid[x][y]
        return -1
    
    def reset(self):
        """重置网格状态为全正常"""
        for x in range(config.GRID_COLS):
            for y in range(config.GRID_ROWS):
                self.grid[x][y] = 0
                self.soft_weights[x][y] = config.WEIGHT_SOFT_MIN