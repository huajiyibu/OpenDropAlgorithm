import json
import config

class Parser:
    def __init__(self, grid, astar):
        """初始化解析器"""
        self.grid = grid
        self.astar = astar
        self.droplets = {}
        self.commands = []
        self.current_index = 0
        self.loop_stack = []
        self.wait_time = 0
        self.status = "idle"  # idle, running, paused, error
        self.log = []
        self.merge_info = None
    
    def load_json(self, json_str):
        """加载JSON指令"""
        try:
            new_commands = json.loads(json_str)
            # 保存当前执行状态
            old_command_count = len(self.commands)
            new_command_count = len(new_commands)
            
            # 如果新命令数量少于当前索引，需要调整索引
            if self.current_index > new_command_count:
                self.current_index = new_command_count
            
            # 更新命令列表
            self.commands = new_commands
            
            # 不重置loop_stack，保留循环状态
            # 不重置wait_time，保留等待状态
            self.status = "idle"
            self.log.append("JSON loaded successfully")
            return True
        except json.JSONDecodeError as e:
            self.log.append(f"JSON parse error: {str(e)}")
            return False
    
    def load_file(self, file_path):
        """从文件加载JSON指令"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                json_str = f.read()
            return self.load_json(json_str)
        except Exception as e:
            self.log.append(f"File load error: {str(e)}")
            return False
    
    def step(self, current_time):
        """执行一步指令"""
        # 处理等待时间
        if self.wait_time > 0:
            if current_time >= self.wait_time:
                self.wait_time = 0
            else:
                return
        
        # 检查是否还有指令
        if self.current_index >= len(self.commands) and not self.loop_stack:
            self.status = "idle"
            return
        
        # 处理循环栈
        if self.loop_stack:
            loop_info = self.loop_stack[-1]
            if loop_info["remaining"] > 0:
                self.current_index = loop_info["start_idx"]
                loop_info["remaining"] -= 1
            else:
                self.loop_stack.pop()
        
        # 执行当前指令
        if self.current_index < len(self.commands):
            command = self.commands[self.current_index]
            self.execute_command(command, current_time)
            self.current_index += 1
    
    def execute_command(self, command, current_time):
        """执行单个指令"""
        cmd = command.get("cmd")
        
        if cmd == "SET_CONTAM":
            self.execute_set_contam(command)
        elif cmd == "CREATE":
            self.execute_create(command)
        elif cmd == "MOVE":
            self.execute_move(command)
        elif cmd == "MERGE":
            self.execute_merge(command)
        elif cmd == "WAIT":
            self.execute_wait(command, current_time)
        elif cmd == "IF_STATUS":
            self.execute_if_status(command)
        elif cmd == "LOOP":
            self.execute_loop(command)
        elif cmd == "REMOVE":
            self.execute_remove(command)
        else:
            self.log.append(f"Unknown command: {cmd}")
    
    def execute_set_contam(self, command):
        """执行污染设置指令"""
        level = command.get("level")
        # 这里简化处理，实际应该根据坐标设置污染
        # 假设指令中包含坐标信息
        if "pos" in command:
            x, y = command["pos"]
            if level == "Level-A":
                self.grid.set_status(x, y, 2)  # 硬故障
                self.log.append(f"Set contamination Level-A at ({x}, {y})")
            elif level == "Level-B":
                self.grid.set_status(x, y, 1)  # 软故障
                self.log.append(f"Set contamination Level-B at ({x}, {y})")
    
    def execute_create(self, command):
        """执行创建液滴指令"""
        droplet_id = command.get("id")
        pos = command.get("pos")
        if droplet_id and pos:
            # 直接使用Droplet类，避免循环导入
            from droplet import Droplet
            self.droplets[droplet_id] = Droplet(droplet_id, pos[0], pos[1])
            self.log.append(f"Created droplet {droplet_id} at ({pos[0]}, {pos[1]})")
    
    def execute_move(self, command):
        """执行移动指令"""
        droplet_id = command.get("droplet")
        target = command.get("target")
        if droplet_id in self.droplets and target:
            droplet = self.droplets[droplet_id]
            start = droplet.get_position()
            goal = (target[0], target[1])
            
            # 收集其他液滴
            other_droplets = [d for d in self.droplets.values() if d.id != droplet_id]
            
            # 调用A*规划路径
            path = self.astar.plan(start, goal, other_droplets)
            if path:
                droplet.set_target(target[0], target[1])
                droplet.set_path(path)
                self.log.append(f"Planned path for {droplet_id} from {start} to {goal}")
            else:
                droplet.set_status("stuck")
                self.log.append(f"Path planning failed for {droplet_id} from {start} to {goal}")
    
    def execute_merge(self, command):
        """执行液滴合并指令"""
        droplet1_id = command.get("droplet1")
        droplet2_id = command.get("droplet2")
        new_droplet_id = command.get("new_id")
        target = command.get("target")
        
        if droplet1_id in self.droplets and droplet2_id in self.droplets and new_droplet_id and target:
            # 获取两个液滴
            droplet1 = self.droplets[droplet1_id]
            droplet2 = self.droplets[droplet2_id]
            
            # 计算最佳合并点
            merge_point = self.find_best_merge_point(droplet1, droplet2, target)
            
            if merge_point:
                # 为两个液滴规划路径到合并点
                # 注意：这里不考虑两个液滴之间的避让，因为它们最终要合并
                # 所以在规划时，将other_droplets设为空（除了两个合并液滴外没有其他液滴）
                other_droplets = [d for d in self.droplets.values() if d.id != droplet1_id and d.id != droplet2_id]
                
                path1 = self.astar.plan(droplet1.get_position(), merge_point, [])
                path2 = self.astar.plan(droplet2.get_position(), merge_point, [])
                
                if path1 and path2:
                    # 设置路径
                    droplet1.set_target(merge_point[0], merge_point[1])
                    droplet1.set_path(path1)
                    droplet2.set_target(merge_point[0], merge_point[1])
                    droplet2.set_path(path2)
                    
                    # 记录合并信息
                    self.merge_info = {
                        "droplet1": droplet1_id,
                        "droplet2": droplet2_id,
                        "new_id": new_droplet_id,
                        "merge_point": merge_point,
                        "target": target
                    }
                    self.log.append(f"Planning merge of {droplet1_id} and {droplet2_id} at {merge_point}, then move to {target}")
                else:
                    self.log.append("Path planning failed for merge operation")
            else:
                self.log.append("Failed to find best merge point")
    
    def execute_remove(self, command):
        """执行移除液滴指令"""
        droplet_id = command.get("droplet")
        if droplet_id in self.droplets:
            droplet = self.droplets[droplet_id]
            # 检查液滴是否到达目标位置
            if droplet.is_at_target():
                del self.droplets[droplet_id]
                self.log.append(f"Removed droplet {droplet_id} (reached target)")
            else:
                self.log.append(f"Cannot remove droplet {droplet_id} (not at target)")
        else:
            self.log.append(f"Droplet {droplet_id} not found")
    
    def find_best_merge_point(self, droplet1, droplet2, target):
        """寻找最佳合并点"""
        best_point = None
        best_cost = float('inf')
        
        # 遍历所有可能的合并点
        for x in range(16):
            for y in range(8):
                # 检查该点是否可到达
                if self.grid.get_weight(x, y) < 99999:
                    # 计算代价：droplet1到合并点的距离 + droplet2到合并点的距离 + 合并点到目标的距离
                    cost1 = abs(droplet1.x - x) + abs(droplet1.y - y)
                    cost2 = abs(droplet2.x - x) + abs(droplet2.y - y)
                    cost3 = abs(x - target[0]) + abs(y - target[1])
                    total_cost = cost1 + cost2 + cost3
                    
                    # 更新最佳点
                    if total_cost < best_cost:
                        best_cost = total_cost
                        best_point = (x, y)
        
        return best_point
    
    def execute_wait(self, command, current_time):
        """执行等待指令"""
        ms = command.get("ms", 0)
        self.wait_time = current_time + ms
        self.log.append(f"Waiting for {ms} ms")
    
    def execute_if_status(self, command):
        """执行条件判断指令"""
        condition = command.get("condition")
        then_commands = command.get("then", [])
        
        # 简化处理：检查液滴状态
        # 格式："D1.stuck==true"
        if condition:
            parts = condition.split(".")
            if len(parts) == 2:
                droplet_id, status_part = parts
                status_check = status_part.split("==")
                if len(status_check) == 2:
                    status, value = status_check
                    value = value.lower() == "true"
                    
                    if droplet_id in self.droplets:
                        droplet = self.droplets[droplet_id]
                        if getattr(droplet, "status") == status and value:
                            # 执行then分支
                            for cmd in then_commands:
                                self.execute_command(cmd, 0)
    
    def execute_loop(self, command):
        """执行循环指令"""
        count = command.get("count", 1)
        body = command.get("body", [])
        
        if count > 0 and body:
            # 压入循环栈
            self.loop_stack.append({
                "start_idx": self.current_index + 1,  # 循环体开始位置
                "remaining": count,  # 剩余循环次数
                "body": body  # 循环体指令
            })
            # 将循环体指令插入到当前位置后
            self.commands = self.commands[:self.current_index + 1] + body + self.commands[self.current_index + 1:]
    
    def get_droplets(self):
        """获取所有液滴"""
        return list(self.droplets.values())
    
    def get_droplet(self, droplet_id):
        """获取指定液滴"""
        return self.droplets.get(droplet_id)
    
    def reset(self):
        """重置解析器"""
        self.droplets = {}
        self.commands = []
        self.current_index = 0
        self.loop_stack = []
        self.wait_time = 0
        self.status = "idle"
        self.log = []
        self.merge_info = None
    
    def get_log(self):
        """获取日志"""
        return self.log
    
    def clear_log(self):
        """清空日志"""
        self.log = []